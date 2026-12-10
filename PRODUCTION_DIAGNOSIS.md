# Production Diagnosis: Unicode Search Issue

## Problem Identified

**Root Cause**: Unicode normalization issue in search functionality.

The player name "ＲＥＢＬ" (full-width Unicode characters) cannot be found when searching for "rebl" (ASCII characters) because:

1. **Database stores**: Full-width Unicode characters "ＲＥＢＬ" (U+FF32, U+FF25, U+FF22, U+FF2C)
2. **User searches for**: ASCII characters "rebl" (U+0072, U+0065, U+0062, U+006C)
3. **Search uses**: PostgreSQL `ilike` operator which is case-insensitive but does NOT perform Unicode normalization

## Evidence from Production

### Test Results (December 10, 2026)

```bash
# Search for ASCII "rebl" - FAILS
GET /api/v1/replays/files?keyword=rebl
Response: {"items":[], "next_cursor":null}

# Search for full-width "ＲＥＢＬ" - WORKS
GET /api/v1/replays/files?keyword=ＲＥＢＬ
Response: {"items":[...50 results...], "next_cursor":...}

# Player filter with ASCII "rebl" - FAILS
GET /api/v1/replays/files?player=rebl
Response: {"items":[], "next_cursor":null}

# Player filter with full-width "ＲＥＢＬ" - WORKS
GET /api/v1/replays/files?player=ＲＥＢＬ
Response: {"items":[...50 results...], "next_cursor":...}
```

### Data Analysis

Sample of 100 recent replays shows:
- Player names include: 'Duhaime', '２０ＤＫ', '７６', '＠＠＠＠', 'ＭＩＪＯ', 'ＰＯＯＮ', 'ＲＥＢＬ', 'ＴＵＲＮ'
- Most names use full-width Unicode characters (common in Japanese gaming contexts)
- Only 1 unique connect code in sample: 'DHME#332'

## Why This Wasn't Caught in Testing

1. **Local testing used ASCII data**: Our test data used "Mechazuber" (ASCII) which works fine
2. **No Unicode test cases**: Test suite didn't include full-width Unicode characters
3. **Both versions have the same bug**: This is NOT a Tailwind regression - it's a pre-existing issue

## The Real Issue

This is **not a Tailwind refactor regression**. The Unicode normalization issue exists in both:
- Pre-tailwind version (commit a7c6b8f^)
- Current version (HEAD)

The user likely noticed it after the Tailwind refactor because:
1. They happened to test with a Unicode name
2. The new UI made them more aware of the search functionality
3. They may have been searching for players with full-width names

## Solution Options

### Option 1: Unicode Normalization in Application Code (Recommended)

Normalize both the search query and database values to NFKC (Compatibility Decomposition, Canonical Composition) before comparison:

```python
import unicodedata

def normalize_search_term(term: str) -> str:
    """Normalize search term for Unicode compatibility"""
    return unicodedata.normalize('NFKC', term)

# In the search logic:
normalized_keyword = normalize_search_term(keyword)
# Then search with normalized_keyword
```

**Pros**: 
- Works with any database
- Can be applied at application level
- No database migration needed

**Cons**: 
- Requires normalization on every search
- Might need to normalize stored data too for consistent results

### Option 2: PostgreSQL Collation

Use a Unicode-aware collation in PostgreSQL:

```sql
ALTER DATABASE your_db_name COLLATE "und-x-icu";
-- Or for specific columns:
ALTER TABLE player ALTER COLUMN display_name TYPE VARCHAR(255) COLLATE "und-x-icu";
```

**Pros**: 
- Database handles normalization automatically
- Better performance (database-level optimization)

**Cons**: 
- Requires database migration
- PostgreSQL version dependent (ICU support)
- Might affect other queries

### Option 3: Normalize on Insert

Normalize all player names when they're inserted into the database:

```python
# In the ingest/service layer:
display_name = unicodedata.normalize('NFKC', display_name)
tag = unicodedata.normalize('NFKC', tag)
```

**Pros**: 
- Only need to normalize once (on insert)
- All searches work without additional normalization
- Consistent data

**Cons**: 
- Requires data migration for existing records
- Might change how names are displayed
- Need to handle updates correctly

## Recommended Approach

**Option 1 (Application-level normalization)** is recommended because:
1. No database migration required
2. Can be deployed immediately
3. Works with both SQLite (for testing) and PostgreSQL (production)
4. Can be added to the existing search logic with minimal changes

## Implementation Plan

1. Add Unicode normalization function to backend
2. Normalize search terms in `list_files` endpoint
3. Add test cases with full-width Unicode characters
4. Deploy and test with production data
5. Consider Option 3 (normalize on insert) for long-term consistency

## Files to Modify

- `backend/app/api/v1/replays.py` - Add normalization to search logic
- `backend/tests/test_nametag_search.py` - Add Unicode test cases
- `backend/app/services/peppi_ingest.py` - Optionally normalize on insert (future)

## Testing

After implementing the fix, test with:
```bash
# Should now work:
curl "https://slippi-server.dizzyforpresident.org/api/v1/replays/files?keyword=rebl"
curl "https://slippi-server.dizzyforpresident.org/api/v1/replays/files?player=rebl"

# Should still work:
curl "https://slippi-server.dizzyforpresident.org/api/v1/replays/files?keyword=ＲＥＢＬ"
curl "https://slippi-server.dizzyforpresident.org/api/v1/replays/files?player=ＲＥＢＬ"
```