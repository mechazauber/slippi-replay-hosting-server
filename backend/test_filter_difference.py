"""
Test to demonstrate the difference between keyword and player filters.
This should show why the new "Player" input doesn't work like the old keyword search.
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///test_filter_diff.db")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.file import File
from app.models.game import Game
from app.models.player import Player
from app.api.v1.replays import list_files


def test_keyword_vs_player_filter_difference():
    """
    Demonstrate that keyword and player filters behave differently.
    
    The keyword filter uses an EXISTS subquery and searches multiple fields.
    The player filter applies to the joined Player table directly.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    
    try:
        # Create a game with multiple players
        file = File(name="multi_player_game.slp", folder="test_repo", size_bytes=1024)
        db.add(file)
        db.flush()
        
        game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
        db.add(game)
        db.flush()
        
        # Player 1 with tag "TEST"
        player1 = Player(
            game_id=game._id,
            port=1,
            display_name="Alice",
            tag="TEST",
            connect_code="ALICE#123",
            character_id=2,
        )
        db.add(player1)
        
        # Player 2 with different tag
        player2 = Player(
            game_id=game._id,
            port=2,
            display_name="Bob",
            tag="OTHER",
            connect_code="BOB#456",
            character_id=9,
        )
        db.add(player2)
        db.commit()
        
        # Test 1: Keyword search should find the game
        result_keyword = list_files(
            db=db, limit=50, cursor=None, date_from=None, date_to=None,
            keyword="TEST", character=None, costume=None, ranked=None,
            player=None, rank=None, min_rank=None, max_rank=None,
            repository=None, tournament=None, source=None, collection=None,
            handwarmer=None, include_handwarmers=None, current_user=None,
        )
        print(f"Keyword search for 'TEST': found {len(result_keyword.items)} results")
        assert len(result_keyword.items) > 0, "Keyword search should find game with tag 'TEST'"
        
        # Test 2: Player filter should also find the game
        result_player = list_files(
            db=db, limit=50, cursor=None, date_from=None, date_to=None,
            keyword=None, character=None, costume=None, ranked=None,
            player="TEST", rank=None, min_rank=None, max_rank=None,
            repository=None, tournament=None, source=None, collection=None,
            handwarmer=None, include_handwarmers=None, current_user=None,
        )
        print(f"Player filter for 'TEST': found {len(result_player.items)} results")
        
        # Both should find the game, but let's see if there's a difference
        if len(result_player.items) == 0:
            print("\n⚠️  BUG FOUND: Player filter doesn't find the game!")
            print("This is likely because the player filter applies to the joined Player table")
            print("and doesn't use an EXISTS subquery like the keyword filter does.")
        else:
            print("\n✓ Both filters work correctly")
        
        print(f"\nKeyword results: {[item.name for item in result_keyword.items]}")
        print(f"Player results: {[item.name for item in result_player.items]}")
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    test_keyword_vs_player_filter_difference()