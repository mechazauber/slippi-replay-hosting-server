# Unicode Search Fix for Production

## The Actual Problem

The issue is more nuanced than initially thought:

1. **Database stores**: "ＲＥＢＬ" (full-width Unicode, U+FF32 U+FF25 U+FF22 U+FF2C)
2. **User searches**: "rebl" (ASCII, U+0072 U+0065 U+0062 U+006C)
3. **NFKC normalization**:
   - "ＲＥＢＬ" → "REBL" (uppercase ASCII)
   - "rebl" → "rebl" (stays lowercase ASCII)
4. **Case-insensitive comparison**: "rebl" vs "REBL" → MATCH!

## The Solution

We need to normalize the **database values** during the query, not just the search term.

### For PostgreSQL (Production)

PostgreSQL has a built-in `normalize()` function that can normalize text during queries:

```sql
SELECT * FROM player 
WHERE normalize(display_name, 'NFKC') ILIKE '%rebl%'
```

### Implementation

We need to use SQLAlchemy's `func.normalize()` to call the PostgreSQL normalize function:

```python
from sqlalchemy import func

# Normalize the column during comparison
normalized_display_name = func.normalize(Player.display_name, 'NFKC')
conditions.append(normalized_display_name.ilike(f"%{search_term.lower()}%"))
```

### For SQLite (Testing)

SQLite doesn't have a built-in normalize function, so we have two options:

1. **Register a custom function**: Add a Python function to SQLite
2. **Normalize on insert**: Normalize data when it's inserted into the database
3. **Skip Unicode tests in SQLite**: Only test the normalization logic, not the actual search

## Recommended Approach

**Normalize on insert** is the best long-term solution because:
- It's a one-time cost
- All searches work without additional normalization
- Works with both SQLite and PostgreSQL
- Improves data consistency

## Files to Modify

1. **backend/app/services/peppi_ingest.py** - Normalize player names on insert
2. **backend/app/api/v1/replays.py** - Use PostgreSQL normalize() for production queries
3. **backend/tests/** - Add Unicode test cases

## Immediate Fix for Production

Since production uses PostgreSQL, we can use the `normalize()` function directly in queries. This will work immediately without requiring data migration.