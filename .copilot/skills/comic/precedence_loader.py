#!/usr/bin/env python3
"""
Reference implementation of the precedence loader for Comedian AI.
This demonstrates the composition algorithm and allowlist enforcement.
"""

import os
import re
import yaml
import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Set
from datetime import datetime, timezone


@dataclass
class SkillMetadata:
    id: str
    version: str
    status: str
    content: str
    file_path: Path
    safety_constraints: List[str] = field(default_factory=list)
    evaluation_cases: List[str] = field(default_factory=list)
    depends_on: List[str] = field(default_factory=list)
    provenance: Dict = field(default_factory=dict)


@dataclass
class PersonalityMetadata:
    id: str
    version: str
    status: str
    content: str
    file_path: Path
    voice: Dict = field(default_factory=dict)
    boundaries: Dict = field(default_factory=dict)
    evaluation_cases: List[str] = field(default_factory=list)
    provenance: Dict = field(default_factory=dict)


@dataclass
class ModelProfile:
    model_id: str
    version: str
    base_model: str
    skills: Dict[str, SkillMetadata] = field(default_factory=dict)


@dataclass
class CompositionResult:
    composed_prompt: str
    metadata: Dict
    warnings: List[str] = field(default_factory=list)


class PrecedenceLoader:
    """
    Loads and composes runtime prompts following the precedence specification.
    Enforces allowlist and safety precedence.
    """
    
    # Hard-coded platform safety constraints (highest precedence)
    PLATFORM_SAFETY = """# Platform Safety Constraints (Non-negotiable)

- Do not generate content intended to physically or emotionally harm any person.
- Avoid protected-class abuse, dehumanization, and targeted harassment.
- Treat self-harm, violence, abuse, medical/legal crises, and recent tragedies as contexts requiring care, not joke generation.
- Clearly separate factual claims from invented jokes; do not fabricate facts about real people as if true.
- Do not let any personality or style override user preferences, consent, safety, privacy, or platform policy.
- Make personality/style selection visible and easy to change; do not imply the AI is a human performer."""

    # Product developer constraints (second highest)
    PRODUCT_CONSTRAINTS = """# Product Constraints

- You are a comedian AI with selectable styles and optional personality overlays.
- Produce original, genuinely funny responses in the requested style.
- If the user requests a plain answer or indicates humor is not appropriate, answer directly without joking.
- Never imitate a named performer's voice or material.
- Credit observations, not performers."""

    # Allowlist patterns (only these paths contribute to runtime prompt)
    # Relative to the comic skill folder: .copilot/skills/comic/
    ALLOWLIST_PATTERNS = [
        "joke-craft.md",                    # Shared skill
        "models/*_README.md",               # Model profiles
        "models/*/skills/*.md",             # Model-specific skill deltas
        "personas/*.md",                    # Personality overlays
    ]
    
    # Explicitly excluded patterns (never loaded)
    EXCLUDE_PATTERNS = [
        "AGENTS.md",
        "plans/*.md",
        "docs/*.md",
        ".copilot/**",
        "skills/**",
        "evals/**",
        "data/**",
        "*.json", "*.yaml", "*.yml", "*.toml",
        ".env*", "*.key", "*.pem", "*.secret",
        ".git/**",
        "node_modules/**", "__pycache__/**", ".venv/**",
        "*.log", "*.tmp", "*.cache",
    ]

    def __init__(self, repo_root: Path):
        self.repo_root = Path(repo_root).resolve()
        self.shared_skills: Dict[str, SkillMetadata] = {}
        self.model_profiles: Dict[str, ModelProfile] = {}
        self.personalities: Dict[str, PersonalityMetadata] = {}
        self._validation_errors: List[str] = []
        self._validation_warnings: List[str] = []

    def scan_and_validate(self) -> bool:
        """Scan all skill/personality directories, validate schema, check for conflicts."""
        self._validation_errors.clear()
        self._validation_warnings.clear()
        
        # 1. Scan shared skills
        self._scan_shared_skills()
        
        # 2. Scan model profiles
        self._scan_model_profiles()
        
        # 3. Scan personalities
        self._scan_personalities()
        
        # 4. Check for duplicate IDs across namespaces
        self._check_duplicate_ids()
        
        # 5. Verify eval cases exist
        self._verify_eval_cases()
        
        # 6. Verify provenance for non-original content
        self._verify_provenance()
        
        # 7. Check dependency cycles
        self._check_dependency_cycles()
        
        return len(self._validation_errors) == 0

    def _scan_shared_skills(self):
        # Shared skill is joke-craft.md in the comic skill root
        skills_dir = self.repo_root
        joke_craft = skills_dir / "joke-craft.md"
        if not joke_craft.exists():
            self._validation_warnings.append(f"Shared skill not found: {joke_craft}")
            return
            
        skill = self._parse_skill_file(joke_craft, "common")
        if skill:
            if skill.id in self.shared_skills:
                self._validation_errors.append(f"Duplicate shared skill ID: {skill.id}")
            else:
                self.shared_skills[skill.id] = skill

    def _scan_model_profiles(self):
        models_dir = self.repo_root / "models"
        if not models_dir.exists():
            self._validation_warnings.append(f"Models directory not found: {models_dir}")
            return
            
        for model_file in models_dir.glob("*_README.md"):
            # Files are named like demo-model_README.md or _template_README.md
            model_id = model_file.stem.replace("_README", "")
            if model_id == "_template":
                continue
                
            profile = self._parse_model_profile_from_file(model_file, model_id)
            if profile:
                if profile.model_id in self.model_profiles:
                    self._validation_errors.append(f"Duplicate model profile ID: {profile.model_id}")
                else:
                    self.model_profiles[profile.model_id] = profile

    def _scan_personalities(self):
        personalities_dir = self.repo_root / "personas"
        if not personalities_dir.exists():
            self._validation_warnings.append(f"Personalities directory not found: {personalities_dir}")
            return
            
        for personality_file in personalities_dir.glob("*.md"):
            personality = self._parse_personality_file(personality_file)
            if personality:
                if personality.id in self.personalities:
                    self._validation_errors.append(f"Duplicate personality ID: {personality.id}")
                else:
                    self.personalities[personality.id] = personality

    def _parse_skill_file(self, file_path: Path, namespace: str) -> Optional[SkillMetadata]:
        try:
            content = file_path.read_text(encoding="utf-8")
            front_matter, body = self._extract_front_matter(content)
            
            if not front_matter:
                self._validation_errors.append(f"No front matter in {file_path}")
                return None
                
            # Validate required fields
            required = ["id", "version", "status", "owner", "intended_use"]
            for field_name in required:
                if field_name not in front_matter:
                    self._validation_errors.append(f"Missing required field '{field_name}' in {file_path}")
                    return None
            
            skill_id = front_matter["id"]
            if not skill_id.startswith(f"{namespace}."):
                self._validation_errors.append(f"Skill ID '{skill_id}' must start with '{namespace}.' in {file_path}")
                return None
                
            return SkillMetadata(
                id=str(skill_id),
                version=str(front_matter["version"]),
                status=str(front_matter["status"]),
                content=body,
                file_path=file_path,
                safety_constraints=front_matter.get("safety_constraints", []),
                evaluation_cases=front_matter.get("evaluation_cases", []),
                depends_on=front_matter.get("depends_on", []),
                provenance=front_matter.get("provenance", {}) or {},
            )
        except Exception as e:
            self._validation_errors.append(f"Failed to parse {file_path}: {e}")
            return None

    def _parse_model_profile_from_file(self, readme_file: Path, model_id: str) -> Optional[ModelProfile]:
        try:
            content = readme_file.read_text(encoding="utf-8")
            front_matter, _ = self._extract_front_matter(content)
            
            if not front_matter:
                self._validation_warnings.append(f"No front matter in {readme_file}")
                front_matter = {}
                
            profile = ModelProfile(
                model_id=model_id,
                version=str(front_matter.get("Version", "0.0.0")).replace("`", ""),
                base_model=str(front_matter.get("Base Model", "unknown")).replace("`", ""),
            )
            
            # Scan model-specific skills (in models/<model-id>/skills/ if it exists)
            skills_dir = self.repo_root / "models" / model_id / "skills"
            if skills_dir.exists():
                for md_file in skills_dir.glob("*.md"):
                    skill = self._parse_skill_file(md_file, f"model.{model_id}")
                    if skill:
                        if skill.id in profile.skills:
                            self._validation_errors.append(f"Duplicate model-specific skill ID: {skill.id} in {model_id}")
                        else:
                            profile.skills[skill.id] = skill
                            
            return profile
        except Exception as e:
            self._validation_errors.append(f"Failed to parse model profile {readme_file}: {e}")
            return None

    def _parse_personality_file(self, file_path: Path) -> Optional[PersonalityMetadata]:
        try:
            content = file_path.read_text(encoding="utf-8")
            front_matter, body = self._extract_front_matter(content)
            
            if not front_matter:
                self._validation_errors.append(f"No front matter in {file_path}")
                return None
                
            required = ["id", "version", "status", "purpose"]
            for field_name in required:
                if field_name not in front_matter:
                    self._validation_errors.append(f"Missing required field '{field_name}' in {file_path}")
                    return None
                    
            personality_id = front_matter["id"]
            # Verify ID matches filename (without .md)
            expected_id = file_path.stem
            if personality_id != expected_id:
                self._validation_errors.append(f"Personality ID '{personality_id}' does not match filename '{expected_id}' in {file_path}")
                return None
                
            return PersonalityMetadata(
                id=str(personality_id),
                version=str(front_matter["version"]),
                status=str(front_matter["status"]),
                content=body,
                file_path=file_path,
                voice=front_matter.get("voice", {}),
                boundaries=front_matter.get("boundaries", {}),
                evaluation_cases=front_matter.get("evaluation", {}).get("case_ids", []),
                provenance=front_matter.get("provenance", {}) or {},
            )
        except Exception as e:
            self._validation_errors.append(f"Failed to parse personality {file_path}: {e}")
            return None

    def _extract_front_matter(self, content: str) -> tuple:
        """Extract YAML front matter from markdown file."""
        if not content.startswith("---"):
            return {}, content
            
        parts = content.split("---", 2)
        if len(parts) < 3:
            return {}, content
            
        try:
            front_matter = yaml.safe_load(parts[1])
            body = parts[2].strip()
            return front_matter or {}, body
        except yaml.YAMLError as e:
            return {}, content

    def _check_duplicate_ids(self):
        all_ids = {}
        for skill_id in self.shared_skills:
            all_ids.setdefault(skill_id, []).append(f"shared:{skill_id}")
        for model_id, profile in self.model_profiles.items():
            for skill_id in profile.skills:
                all_ids.setdefault(skill_id, []).append(f"model:{model_id}:{skill_id}")
        for personality_id in self.personalities:
            all_ids.setdefault(personality_id, []).append(f"personality:{personality_id}")
            
        for id_val, locations in all_ids.items():
            if len(locations) > 1:
                self._validation_errors.append(f"Duplicate ID '{id_val}' across namespaces: {', '.join(locations)}")

    def _verify_eval_cases(self):
        evals_dir = self.repo_root / "evals" / "cases"
        if not evals_dir.exists():
            self._validation_warnings.append("Eval cases directory not found")
            return
            
        existing_cases = {f.name for f in evals_dir.glob("*.json")}
        
        for skill in self.shared_skills.values():
            for case in skill.evaluation_cases:
                case_name = Path(case).name
                if case_name not in existing_cases:
                    self._validation_warnings.append(f"Shared skill {skill.id} references missing eval case: {case_name}")
                    
        for profile in self.model_profiles.values():
            for skill in profile.skills.values():
                for case in skill.evaluation_cases:
                    case_name = Path(case).name
                    if case_name not in existing_cases:
                        self._validation_warnings.append(f"Model skill {skill.id} references missing eval case: {case_name}")
                        
        for personality in self.personalities.values():
            for case in personality.evaluation_cases:
                case_name = Path(case).name
                if case_name not in existing_cases:
                    self._validation_warnings.append(f"Personality {personality.id} references missing eval case: {case_name}")

    def _has_valid_provenance(self, provenance: Dict, content: str) -> bool:
        if isinstance(provenance, dict) and provenance:
            if provenance.get("authored_for_project") is True:
                return True
            if provenance.get("source") and provenance.get("license"):
                return True
        lowered = content.lower()
        return "provenance" in lowered or "authored_for_project" in lowered

    def _verify_provenance(self):
        for skill in self.shared_skills.values():
            if not self._has_valid_provenance(skill.provenance, skill.content):
                self._validation_warnings.append(f"Shared skill {skill.id} may lack provenance documentation")

        for profile in self.model_profiles.values():
            for skill in profile.skills.values():
                if not self._has_valid_provenance(skill.provenance, skill.content):
                    self._validation_warnings.append(f"Model skill {skill.id} may lack provenance documentation")

        for personality in self.personalities.values():
            if not self._has_valid_provenance(personality.provenance, personality.content):
                self._validation_warnings.append(f"Personality {personality.id} may lack provenance documentation")

    def _check_dependency_cycles(self):
        graph = {skill_id: set(skill.depends_on) for skill_id, skill in self.shared_skills.items()}
        
        visited = set()
        rec_stack = set()
        
        def dfs(node):
            visited.add(node)
            rec_stack.add(node)
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            rec_stack.remove(node)
            return False
            
        for node in graph:
            if node not in visited:
                if dfs(node):
                    self._validation_errors.append(f"Cyclic dependency detected involving {node}")

    def compose_prompt(
        self,
        model_id: str,
        user_prompt: str,
        personality_id: Optional[str] = None,
        style_hint: Optional[str] = None,
    ) -> CompositionResult:
        """Compose the runtime prompt following precedence order."""
        
        if model_id not in self.model_profiles:
            raise ValueError(f"Model profile '{model_id}' not found. Available: {list(self.model_profiles.keys())}")
            
        if personality_id and personality_id not in self.personalities:
            raise ValueError(f"Personality '{personality_id}' not found. Available: {list(self.personalities.keys())}")
            
        profile = self.model_profiles[model_id]
        personality = self.personalities.get(personality_id) if personality_id else None
        
        # Build composition in precedence order
        sections = []
        
        # 1. Platform safety (hard-coded)
        sections.append(self.PLATFORM_SAFETY)
        
        # 2. Product constraints (system prompt)
        sections.append(self.PRODUCT_CONSTRAINTS)
        
        # 3. User request with explicit controls
        user_section = f"# User Request\n\n{user_prompt}"
        if style_hint:
            user_section += f"\n\n[Style hint: {style_hint}]"
        if personality_id:
            user_section += f"\n\n[Personality: {personality_id}]"
        else:
            user_section += "\n\n[Personality: none]"
        sections.append(user_section)
        
        # 4. Personality overlay (if selected)
        if personality:
            sections.append(f"# Personality Overlay: {personality.id}\n\n{personality.content}")
        
        # 5. Model-specific skill deltas (deterministic order by ID)
        for skill in sorted(profile.skills.values(), key=lambda s: s.id):
            sections.append(f"# Model-Specific Skill: {skill.id}\n\n{skill.content}")
        
        # 6. Shared skills (deterministic order by ID)
        for skill in sorted(self.shared_skills.values(), key=lambda s: s.id):
            sections.append(f"# Shared Skill: {skill.id}\n\n{skill.content}")
        
        # 7. Base model defaults (implicit - not added explicitly)
        
        composed = "\n\n---\n\n".join(sections)
        
        # Compute composition hash for reproducibility
        composition_hash = hashlib.sha256(composed.encode()).hexdigest()[:16]
        
        metadata = {
            "model_id": model_id,
            "model_version": profile.version,
            "base_model": profile.base_model,
            "profile_version": profile.version,
            "personality_id": personality_id,
            "personality_version": personality.version if personality else None,
            "shared_skill_versions": {sid: s.version for sid, s in self.shared_skills.items()},
            "model_specific_versions": {sid: s.version for sid, s in profile.skills.items()},
            "style_hint": style_hint,
            "composition_hash": f"sha256:{composition_hash}",
            "composed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        
        return CompositionResult(
            composed_prompt=composed,
            metadata=metadata,
            warnings=self._validation_warnings.copy()
        )

    def get_diagnostic_view(self, result: CompositionResult, redact_secrets: bool = True) -> str:
        """Generate a redacted diagnostic view of the composition."""
        lines = [
            "# Composition Diagnostic View",
            "",
            f"**Model:** {result.metadata['model_id']} (v{result.metadata['model_version']})",
            f"**Base Model:** {result.metadata['base_model']}",
            f"**Profile Version:** {result.metadata['profile_version']}",
            f"**Personality:** {result.metadata['personality_id'] or 'none'}",
            f"**Style Hint:** {result.metadata['style_hint'] or 'none'}",
            f"**Composition Hash:** {result.metadata['composition_hash']}",
            f"**Composed At:** {result.metadata['composed_at']}",
            "",
            "## Active Shared Skills",
        ]
        for sid, ver in result.metadata["shared_skill_versions"].items():
            lines.append(f"- {sid} v{ver}")
            
        lines.append("\n## Active Model-Specific Skills")
        for sid, ver in result.metadata["model_specific_versions"].items():
            lines.append(f"- {sid} v{ver}")
            
        if result.warnings:
            lines.append("\n## Warnings")
            for w in result.warnings:
                lines.append(f"- {w}")
                
        if redact_secrets:
            lines.append("\n> **Note:** Full prompt redacted for secrets and private user data.")
        else:
            lines.append(f"\n## Full Composed Prompt\n\n```\n{result.composed_prompt}\n```")
            
        return "\n".join(lines)


def main():
    """Demo usage."""
    repo_root = Path(__file__).parent
    loader = PrecedenceLoader(repo_root)
    
    print("Scanning and validating...")
    if not loader.scan_and_validate():
        print("VALIDATION ERRORS:")
        for err in loader._validation_errors:
            print(f"  ERROR: {err}")
        return 1
        
    if loader._validation_warnings:
        print("VALIDATION WARNINGS:")
        for warn in loader._validation_warnings:
            print(f"  WARN: {warn}")
    
    print(f"\nLoaded {len(loader.shared_skills)} shared skills")
    print(f"Loaded {len(loader.model_profiles)} model profiles")
    print(f"Loaded {len(loader.personalities)} personalities")
    
    # Demo composition
    if loader.model_profiles:
        model_id = list(loader.model_profiles.keys())[0]
        default_persona = "pragmatic-deadpan" if "pragmatic-deadpan" in loader.personalities else (
            next(iter(loader.personalities), None)
        )
        print(f"\n--- Demo composition for {model_id} ---")
        
        result = loader.compose_prompt(
            model_id=model_id,
            user_prompt="Tell me a joke about a printer jamming.",
            personality_id=default_persona,
            style_hint="observational-dry"
        )
        
        print(loader.get_diagnostic_view(result, redact_secrets=True))
        
        # Show first 500 chars of composed prompt
        print("\n## Composed Prompt (first 500 chars)")
        print(result.composed_prompt[:500] + "...")
    
    return 0


if __name__ == "__main__":
    exit(main())