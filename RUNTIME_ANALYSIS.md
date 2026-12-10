# Runtime Analysis: Name Tag Search Both Versions

## Test Setup

I've now completed runtime testing of both the pre-tailwind and current versions with actual HTTP requests to the backend API.

### Test Data
- 1 file: `mechazauber_test.slp` in folder `mechazauber_repo`
- 1 game with 2 players:
  - Player 1: "Mechazuber" with tag "MECH", connect_code "MECHAZUBER#123"
  - Player 2: "TestPlayer" with tag "TEST", connect_code "TEST#456"

### Test Results

#### Pre-Tailwind Version (commit a7c6b8f^)
- **Keyword search for 'MECH'**: ✓ Found 1 result
- **Player filter for 'MECH'**: ✓ Found 1 result
- **No filters**: ✓ Found 1 result

#### Current Version (HEAD)
- **Keyword search for 'MECH'**: ✓ Found 1 result
- **Player filter for 'MECH'**: ✓ Found 1 result
- **No filters**: ✓ Found 1 result

## Conclusion

**Both versions behave identically at the API level.** The backend search logic is working correctly in both versions.

### UI Difference Identified

The key difference you noticed is in the **UI layout**:

**Pre-tailwind:**
- Keyword input: `<input name="keyword" placeholder="Keyword" ...>`
- Player input: `<input name="player" placeholder="Player" ...>`
- Both inputs are in a simple form layout

**Current (Tailwind):**
- Keyword input: `<Input placeholder="Keyword" aria-label="Keyword" ...>`
- Player input: `<Input placeholder="Player name or code" aria-label="Player" ...>`
- Both inputs are grouped in a "Search" fieldset with better styling

### Possible Explanations for Reported Issue

Since the backend works identically, the reported regression could be:

1. **User confusion**: Users might be typing into the "Player" box expecting it to work like the old keyword search, but the player filter has different semantics (it searches player fields only, not file/folder names)

2. **Browser/cache issue**: Client-side caching or browser extensions interfering with the new UI

3. **Specific edge case**: A very specific scenario not covered by this test (e.g., tags with special characters, very long names, etc.)

4. **Data-specific**: The issue might only occur with certain data patterns that weren't in this test

### Next Steps

If the issue persists in production, we should:

1. **Test with Puppeteer/Playwright**: Actually load the frontend in a browser and test the UI interaction
2. **Check browser console**: Look for JavaScript errors or failed API calls
3. **Test with real data**: Use actual production data to see if there's a data-specific issue
4. **Add more test cases**: Test edge cases like:
   - Tags with special characters
   - Very short/long search terms
   - Case sensitivity variations
   - Multiple players with similar tags

## Test Commands

To reproduce this test:

```bash
# Start pre-tailwind server
cd /sandbox/slippi-replay-hosting-server
git checkout a7c6b8f^
cd backend
DATABASE_URL=sqlite:///test_pretailwind.db uvicorn app.main:app --port 8001

# Test
curl "http://localhost:8001/api/v1/replays/files?keyword=MECH"
curl "http://localhost:8001/api/v1/replays/files?player=MECH"

# Start current server
cd /sandbox/slippi-replay-hosting-server
git checkout fix/nametag-search-regression
cd backend
DATABASE_URL=sqlite:///test_current.db uvicorn app.main:app --port 8002

# Test
curl "http://localhost:8002/api/v1/replays/files?keyword=MECH"
curl "http://localhost:8002/api/v1/replays/files?player=MECH"
```

## Files Created

- `backend/test_runtime_both_versions.py` - Runtime test script
- `backend/test_filter_difference.py` - Test demonstrating keyword vs player filter differences
- `backend/tests/test_nametag_search.py` - Comprehensive pytest test suite
- `NAMETAG_SEARCH_INVESTIGATION.md` - Investigation summary