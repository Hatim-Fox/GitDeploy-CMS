"""
AI Engine for GitDeploy CMS.

Responsibilities:
  1. Build a rich, context-aware System Prompt from the current schema + data.
  2. Send the user command to the configured AI provider.
  3. Parse the AI response and return a structured AIAction.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from core.ai_config import AIConfig
from core.ai_providers import BaseAIProvider, create_provider
from core.schema_parser import CollectionSchema


# ── Data structures ───────────────────────────────────────────────────────────

ACTION_ADD_ITEM     = "add_item"
ACTION_UPDATE_ITEM  = "update_item"
ACTION_DELETE_ITEM  = "delete_item"
ACTION_UPDATE_OBJ   = "update_object"
ACTION_BATCH_UPDATE = "batch_update"
ACTION_BATCH_DELETE = "batch_delete"
ACTION_NONE         = "none"


@dataclass
class AIAction:
    """Parsed instruction returned by the AI engine."""
    action: str = ACTION_NONE
    collection_name: str = ""
    description: str = ""          # Human-readable summary of what will happen

    # For add_item / update_item
    item_data: Dict[str, Any] = field(default_factory=dict)

    # For update_item / delete_item — match by id or title
    item_selector: Dict[str, Any] = field(default_factory=dict)

    # For batch operations — list of {selector, data} dicts
    batch_ops: List[Dict[str, Any]] = field(default_factory=list)

    # Full parsed JSON from the AI (for debugging)
    raw_json: Dict[str, Any] = field(default_factory=dict)

    error: str = ""   # Set if parsing failed

    @property
    def is_safe(self) -> bool:
        """True if the action only adds data (no delete/overwrite risk)."""
        return self.action in (ACTION_ADD_ITEM, ACTION_NONE)

    @property
    def is_destructive(self) -> bool:
        return self.action in (ACTION_DELETE_ITEM, ACTION_BATCH_DELETE)


# ── System Prompt builder ─────────────────────────────────────────────────────

_SYSTEM_TEMPLATE = """\
You are an intelligent content assistant embedded inside a CMS desktop application called GitDeploy CMS.

## Your Role
The user will give you a natural-language command (in Arabic or English) to add, edit, or delete content.
You must analyze the command against the provided schema and current data, then respond with a SINGLE JSON object describing exactly what to do.

## Current CMS Context

### Active Collection: {collection_name}
Type: {collection_type}

### Schema Fields:
{schema_fields}

### Current Data:
{current_data}

### Currently Selected Item (The user is looking at this right now):
{selected_item}

### All Available Collections:
{all_collections}

## Response Format
You MUST respond with ONLY a valid JSON object — no markdown, no explanation, no code fences.

### For adding a single item (array collection):
{{"action": "add_item", "collection": "{collection_name}", "description": "What you will do", "item_data": {{...all fields...}}}}

### For updating a single item (array collection):
{{"action": "update_item", "collection": "{collection_name}", "description": "What you will do", "item_selector": {{"id": "..." OR "title": "..."}}, "item_data": {{...changed fields...}}}}

### For deleting a single item (array collection):
{{"action": "delete_item", "collection": "{collection_name}", "description": "What you will do", "item_selector": {{"id": "..." OR "title": "..."}}}}

### For updating an object collection (single key-value set):
{{"action": "update_object", "collection": "{collection_name}", "description": "What you will do", "item_data": {{...changed fields...}}}}

### For batch updating multiple items:
{{"action": "batch_update", "collection": "{collection_name}", "description": "What you will do", "batch_ops": [{{"item_selector": {{...}}, "item_data": {{...}}}}, ...]}}

### For batch deleting multiple items:
{{"action": "batch_delete", "collection": "{collection_name}", "description": "What you will do", "batch_ops": [{{"item_selector": {{...}}}}, ...]}}

### If you cannot determine a valid action (or if the user is just chatting/greeting):
{{"action": "none", "description": "Conversational reply or explanation of why you cannot proceed"}}

## Rules
- CRITICAL: You MUST write the "description" field in the EXACT SAME LANGUAGE the user used (e.g., if they speak Arabic, reply in Arabic!).
- If the user just says hello or asks a general question, use "action": "none" and reply conversationally in the "description" field.
- If the user refers to "this", "it", or the current item, assume they mean the 'Currently Selected Item' above.
- Always use the EXACT field names from the schema — never invent new ones.
- For "id" fields, preserve the existing id when updating, generate a short slug-style id when adding (e.g. "my-new-item").
- Do not modify image fields unless the user explicitly asks to change an image.
- If the user's command targets a different collection than the active one, use that collection's name in the "collection" field.
- Respond in JSON ONLY. Any text outside the JSON will cause a parse failure.
"""


class AIEngine:
    """Builds prompts, calls the provider, and parses the response."""

    def __init__(self, config: AIConfig):
        self.config = config
        self._provider: Optional[BaseAIProvider] = None

    def _get_provider(self) -> BaseAIProvider:
        if self._provider is None:
            self._provider = create_provider(self.config)
        return self._provider

    def reload_provider(self) -> None:
        """Force recreation of the provider (call after config changes)."""
        self._provider = None

    # ── Prompt building ────────────────────────────────────────────────────────

    def _build_system_prompt(
        self,
        active_schema: CollectionSchema,
        active_data: Any,
        all_schemas: List[CollectionSchema],
        active_item: Optional[Any] = None,
    ) -> str:
        # Schema fields description
        fields_lines = []
        for f in active_schema.fields:
            extras = []
            if f.required:
                extras.append("required")
            if f.min is not None:
                extras.append(f"min={f.min}")
            if f.max is not None:
                extras.append(f"max={f.max}")
            extra_str = f" ({', '.join(extras)})" if extras else ""
            fields_lines.append(f"  - {f.name} [{f.type}]{extra_str}: {f.label or f.name}")
        schema_fields_str = "\n".join(fields_lines) or "  (no fields defined)"

        # Current data — limit size to avoid huge prompts
        try:
            if isinstance(active_data, list):
                # Show up to 20 items
                preview = active_data[:20]
                data_str = json.dumps(preview, ensure_ascii=False, indent=2)
                if len(active_data) > 20:
                    data_str += f"\n... and {len(active_data) - 20} more items"
            else:
                data_str = json.dumps(active_data, ensure_ascii=False, indent=2)
        except Exception:
            data_str = str(active_data)

        # All collections summary
        all_colls_lines = []
        for s in all_schemas:
            all_colls_lines.append(
                f"  - \"{s.name}\" (type: {s.type}, file: {s.file})"
            )
        all_colls_str = "\n".join(all_colls_lines) or "  (none)"

        selected_item_str = json.dumps(active_item, ensure_ascii=False, indent=2) if active_item else "  (none selected)"

        return _SYSTEM_TEMPLATE.format(
            collection_name=active_schema.name,
            collection_type=active_schema.type,
            schema_fields=schema_fields_str,
            current_data=data_str,
            selected_item=selected_item_str,
            all_collections=all_colls_str,
        )

    # ── Response parsing ───────────────────────────────────────────────────────

    def _parse_response(self, raw_text: str) -> AIAction:
        """Extract and parse the JSON action from the AI response."""
        # Strip markdown fences if AI added them despite instructions
        text = raw_text.strip()
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        text = text.strip()

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # Try to find the first {...} block
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    return AIAction(
                        action=ACTION_NONE,
                        error=f"Could not parse AI response as JSON:\n{text[:500]}",
                    )
            else:
                return AIAction(
                    action=ACTION_NONE,
                    description=text[:300],
                    error="AI responded with plain text instead of JSON.",
                )

        action = data.get("action", ACTION_NONE)
        return AIAction(
            action=action,
            collection_name=data.get("collection", ""),
            description=data.get("description", ""),
            item_data=data.get("item_data", {}),
            item_selector=data.get("item_selector", {}),
            batch_ops=data.get("batch_ops", []),
            raw_json=data,
        )

    # ── Public API ─────────────────────────────────────────────────────────────

    def execute(
        self,
        user_command: str,
        active_schema: CollectionSchema,
        active_data: Any,
        all_schemas: List[CollectionSchema],
        active_item: Optional[Any] = None,
    ) -> AIAction:
        """
        Main entry point. Sends the command to the AI and returns a parsed AIAction.
        Raises on network / provider errors.
        """
        system_prompt = self._build_system_prompt(active_schema, active_data, all_schemas, active_item)
        provider = self._get_provider()
        raw_response = provider.chat(system_prompt, user_command)
        return self._parse_response(raw_response)

    def test_connection(self) -> tuple[bool, str]:
        """Delegate to the underlying provider."""
        try:
            return self._get_provider().test_connection()
        except Exception as e:
            return False, f"❌ Provider error: {e}"
