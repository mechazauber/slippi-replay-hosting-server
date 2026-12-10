"""
Test to demonstrate the name tag search regression.
This test should pass on pre-tailwind but fail on current version.
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///test_regression.db")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.file import File
from app.models.game import Game
from app.models.player import Player
from app.api.v1.replays import list_files


def test_nametag_search_with_special_chars():
    """
    Test that searching for a 4-character name tag works correctly.
    
    This test reproduces the regression where name tag search stopped
    working after the tailwind refactor.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    
    try:
        # Create test data with various name tag formats
        file = File(name="test_replay.slp", folder="test_repo", size_bytes=1024)
        db.add(file)
        db.flush()
        
        game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
        db.add(game)
        db.flush()
        
        # Player with a standard 4-char tag
        player1 = Player(
            game_id=game._id,
            port=1,
            display_name="Test Player",
            tag="TEST",
            connect_code="TEST#123",
            character_id=2,
        )
        db.add(player1)
        
        # Player with tag containing special chars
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
        
        # Test 1: Search by exact 4-char tag
        result = list_files(
            db=db, limit=50, cursor=None, date_from=None, date_to=None,
            keyword="TEST", character=None, costume=None, ranked=None,
            player=None, rank=None, min_rank=None, max_rank=None,
            repository=None, tournament=None, source=None, collection=None,
            handwarmer=None, include_handwarmers=None, current_user=None,
        )
        assert len(result.items) > 0, "Should find replay with tag 'TEST'"
        
        # Test 2: Search by partial tag (case insensitive)
        result = list_files(
            db=db, limit=50, cursor=None, date_from=None, date_to=None,
            keyword="test", character=None, costume=None, ranked=None,
            player=None, rank=None, min_rank=None, max_rank=None,
            repository=None, tournament=None, source=None, collection=None,
            handwarmer=None, include_handwarmers=None, current_user=None,
        )
        assert len(result.items) > 0, "Should find replay with tag 'TEST' (case insensitive)"
        
        # Test 3: Search using player filter
        result = list_files(
            db=db, limit=50, cursor=None, date_from=None, date_to=None,
            keyword=None, character=None, costume=None, ranked=None,
            player="TEST", rank=None, min_rank=None, max_rank=None,
            repository=None, tournament=None, source=None, collection=None,
            handwarmer=None, include_handwarmers=None, current_user=None,
        )
        assert len(result.items) > 0, "Should find replay using player filter with tag 'TEST'"
        
        print("✓ All name tag search tests passed!")
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    test_nametag_search_with_special_chars()