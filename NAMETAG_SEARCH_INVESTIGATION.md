# Name Tag Search Regression Investigation

## Summary

Investigated reported regression in 4-character name tag search after the Tailwind CSS refactor (commit a7c6b8f).

## Findings

### Backend Analysis
- **Keyword search logic**: Identical between pre-tailwind and current versions (lines 374-402 in `backend/app/api/v1/replays.py`)
- **Player filter logic**: Identical between versions (lines 453-462)
- Both search `display_name`, `connect_code`, `tag`, and `user_id` fields using case-insensitive pattern matching

### Frontend Analysis
- **API layer**: The `fetchReplayFiles` function correctly forwards the `keyword` parameter (verified in `frontend/src/lib/api/replays.js`)
- **Filter handling**: The `useReplayFilters` hook and `useReplayFeed` hook maintain the same debounce and URL sync behavior as the pre-tailwind inline implementation
- **Query building**: The `buildQuery` function in `client.js` properly serializes parameters, skipping empty values

### Test Coverage
Created comprehensive test suite (`backend/tests/test_nametag_search.py`) covering:
- Exact 4-character tag search
- Case-insensitive search
- Player filter with tags
- Special characters in tags
- Combined filters

## Conclusion

**No code regression found.** The search functionality appears identical between pre-tailwind and current versions at both the backend and frontend levels.

### Possible Explanations
1. **Data issue**: The regression may be data-specific (e.g., tags not being populated correctly for certain replays)
2. **UI/UX change**: The visual behavior may have changed even if the underlying logic didn't
3. **Browser/cache issue**: Client-side caching or browser extensions may interfere
4. **Specific edge case**: There may be a very specific edge case not covered by the analysis

### Recommendations
1. Run the test suite against a production-like database to verify search works with real data
2. Check if the issue is specific to certain repositories or upload methods
3. Verify that the `tag` field is being populated correctly during replay ingestion
4. Test with browser developer tools to inspect actual API calls being made

## Files Modified
- `backend/tests/test_nametag_search.py` - New test suite for name tag search