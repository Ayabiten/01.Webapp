import logging
from django.db import connection
from django.utils import timezone

logger = logging.getLogger(__name__)

class TagExtractor:
    @staticmethod
    def get_column_type(value):
        """Simple mapping of python types to SQL types for SQLite."""
        if isinstance(value, int):
            return "INTEGER"
        elif isinstance(value, float):
            return "REAL"
        elif isinstance(value, bool):
            return "INTEGER" # SQLite boolean
        else:
            return "TEXT"

    @staticmethod
    def extract_and_save(tags_data):
        """
        Dynamically handles the 'tags' table and saves data.
        """
        if not tags_data:
            return

        with connection.cursor() as cursor:
            # 1. Check if table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tags';")
            table_exists = cursor.fetchone()

            # 2. Extract keys to create/update schema
            # We take the first tag to determine the schema
            first_tag = tags_data[0].get('Tag', {})
            keys = list(first_tag.keys())
            
            if not table_exists:
                logger.info("Creating 'tags' table dynamically.")
                # Create table
                columns = [f"{key} {TagExtractor.get_column_type(first_tag[key])}" for key in keys]
                columns.append("date_of_extract TEXT")
                create_query = f"CREATE TABLE tags (id_auto INTEGER PRIMARY KEY AUTOINCREMENT, {', '.join(columns)});"
                cursor.execute(create_query)
            else:
                # Optional: Handle schema evolution (add missing columns)
                cursor.execute("PRAGMA table_info(tags);")
                existing_cols = [row[1] for row in cursor.fetchall()]
                for key in keys:
                    if key not in existing_cols:
                        col_type = TagExtractor.get_column_type(first_tag[key])
                        cursor.execute(f"ALTER TABLE tags ADD COLUMN {key} {col_type};")

            # 3. Insert data
            now = timezone.now().isoformat()
            for item in tags_data:
                tag = item.get('Tag', {})
                # Filter keys to only those that exist in the table (to avoid errors)
                # But since we just added/created them, it should be fine.
                cols = list(tag.keys())
                placeholders = ", ".join(["?"] * len(cols))
                values = [str(tag[k]) if isinstance(tag[k], (dict, list)) else tag[k] for k in cols]
                
                # Append date_of_extract
                cols.append("date_of_extract")
                placeholders += ", ?"
                values.append(now)

                insert_query = f"INSERT INTO tags ({', '.join(cols)}) VALUES ({placeholders});"
                cursor.execute(insert_query, values)
                
        return len(tags_data)
