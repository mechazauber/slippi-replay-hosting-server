"""
Simple test to verify backend name tag search works.
Run with: DATABASE_URL=sqlite:///test.db pytest test_nametag_backend.py -v
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///test_nametag.db")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.file import File
from app.models.game import Game
from app.models.player import Player
from app.api.v1.replays import list_files
from app.db.session import get_db


def test_nametag_search_backend():
    """Test that the backend can search by 4-character name tag."""
    # Create in-memory database
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    
    try:
        # Create test data
        file = File(name="test_replay.slp", folder="test_repo", size_bytes=1024)
        db.add(file)
        db.flush()
        
        game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
        db.add(game)
        db.flush()
        
        player = Player(
            game_id=game._id,
            port=1,
            display_name="Test Player",
            tag="TEST",  # 4-character name tag
            connect_code="TEST#123",
            character_id=2,
        )
        db.add(player)
        db.commit()
        
        # Call the list_files function directly with keyword search
        result = list_files(
            db=db,
            limit=50,
            cursor=None,
            date_from=None,
            date_to=None,
            keyword="TEST",
            character=None,
            costume=None,
            ranked=None,
            player=None,
            rank=None,
            min_rank=None,
            max_rank=None,
            repository=None,
            tournament=None,
            source=None,
            collection=None,
            handwarmer=None,
            include_handwarmers=None,
            current_user=None,
        )
        
        # Should find the replay
        assert len(result.items) > 0, f"Expected to find replay with tag 'TEST', got {len(result.items)} results"
        assert result.items[0].name == "test_replay.slp"
        
        print("✓ Backend keyword search for 4-char name tag works!")
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    test_nametag_search_backend()