import json
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

class SchemaField(BaseModel):
    name: str
    type: Literal["string", "text", "number", "image", "boolean", "image_array"]
    label: Optional[str] = None
    required: bool = False
    min: Optional[float] = None
    max: Optional[float] = None
    rows: Optional[int] = 5

class CollectionSchema(BaseModel):
    name: str
    file: str
    type: Literal["array", "object"]
    fields: List[SchemaField]
    
    # Used for arrays to identify items
    id_field: Optional[str] = "id"

class ProjectSchema(BaseModel):
    collections: List[CollectionSchema]
    uploads_path: str = "public/uploads"

class SchemaParser:
    @staticmethod
    def parse_schema(schema_json: str) -> ProjectSchema:
        """Parses the schema JSON string and returns a ProjectSchema model."""
        try:
            data = json.loads(schema_json)
            return ProjectSchema(**data)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format for schema: {e}")
        except Exception as e:
            raise ValueError(f"Schema validation error: {e}")

    @staticmethod
    def default_schema() -> ProjectSchema:
        """Returns a minimal default schema to start with."""
        return ProjectSchema(
            collections=[
                CollectionSchema(
                    name="Site Settings",
                    file="data/settings.json",
                    type="object",
                    fields=[
                        SchemaField(name="site_name", type="string", label="Site Name"),
                        SchemaField(name="description", type="text", label="Site Description")
                    ]
                )
            ]
        )
