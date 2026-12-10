"""
Test suite for name tag search functionality.

This test verifies that searching by 4-character name tags works correctly
in both the keyword search and player filter.
"""
import pytest
from app.models.file import File
from app.models.game import Game
from app.models.player import Player


def _seed_test_data(db):
    """Create test replay with players having various tag formats."""
    file = File(name="test_replay.slp", folder="test_repo", size_bytes=1024)
    db.add(file)
    db.flush()
    
    game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
    db.add(game)
    db.flush()
    
    # Player with standard 4-char tag
    player1 = Player(
        game_id=game._id,
        port=1,
        display_name="Test Player",
        tag="TEST",
        connect_code="TEST#123",
        character_id=2,
    )
    db.add(player1)
    
    # Player with tag containing special characters
    player2 = Player(
        game_id=game._id,
        port=2,
        display_name="Special Player",
        tag="S#P!",
        connect_code="SPECIAL#456",
        character_id=9,
    )
    db.add(player2)
    db.commit()
    
    return file._id


def test_keyword_search_finds_by_nametag(client, db_session):
    """Test that keyword search finds replays by player name tag."""
    _seed_test_data(db_session)
    
    # Search for exact tag
    response = client.get("/api/v1/replays/files?keyword=TEST")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0, "Keyword search should find replay with tag 'TEST'"
    assert data["items"][0]["name"] == "test_replay.slp"


def test_keyword_search_is_case_insensitive(client, db_session):
    """Test that keyword search is case insensitive for name tags."""
    _seed_test_data(db_session)
    
    # Search with lowercase
    response = client.get("/api/v1/replays/files?keyword=test")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0, "Keyword search should be case insensitive"


def test_player_filter_finds_by_nametag(client, db_session):
    """Test that player filter finds replays by player name tag."""
    _seed_test_data(db_session)
    
    # Search using player filter
    response = client.get("/api/v1/replays/files?player=TEST")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0, "Player filter should find replay with tag 'TEST'"
    assert data["items"][0]["name"] == "test_replay.slp"


def test_keyword_search_with_special_chars_in_tag(client, db_session):
    """Test that keyword search works with tags containing special characters."""
    _seed_test_data(db_session)
    
    # Search for tag with special chars (URL encoded)
    response = client.get("/api/v1/replays/files?keyword=S%23P%21")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0, "Should find replay with special char tag"


def test_nametag_search_combines_with_other_filters(client, db_session):
    """Test that name tag search works when combined with other filters."""
    _seed_test_data(db_session)
    
    # Search with keyword and character filter
    response = client.get("/api/v1/replays/files?keyword=TEST&character=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) > 0, "Should find replay with tag and character filter"