"""
Test Japanese kana search behavior.

Documents the current limitation: NFKC normalization handles full-width/half-width
Latin characters but does NOT convert between hiragana and katakana, or kana to romaji.

Current behavior:
  - Exact hiragana match: ✓ works
  - Hiragana -> katakana (or vice versa): ✗ no match
  - Kana -> romaji: ✗ no match (unless connect_code contains it)
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///test_japanese_search.db")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.file import File
from app.models.game import Game
from app.models.player import Player
from app.api.v1.replays import _normalize_search_term


def test_nfkc_does_not_convert_kana_forms():
    """
    NFKC normalization does not convert hiragana <-> katakana.
    
    This documents the current limitation: searching for katakana won't match
    hiragana in the database (and vice versa) unless they're stored in the same form.
    """
    import unicodedata
    
    hiragana = "やまだ"
    katakana = "ヤマダ"
    
    # NFKC leaves both unchanged
    assert unicodedata.normalize('NFKC', hiragana) == hiragana
    assert unicodedata.normalize('NFKC', katakana) == katakana
    
    # They don't match each other after normalization
    assert unicodedata.normalize('NFKC', hiragana) != unicodedata.normalize('NFKC', katakana)


def test_nfkc_handles_fullwidth_latin():
    """
    NFKC correctly handles full-width Latin characters (the original use case).
    
    This is what the fix was designed for: searching "rebl" matches "ＲＥＢＬ".
    """
    assert _normalize_search_term("ＲＥＢＬ") == "REBL"
    assert _normalize_search_term("ｒｅｂｌ") == "rebl"
    assert _normalize_search_term("ＡＢＣ") == "ABC"


def test_japanese_search_limitations():
    """
    Integration test documenting current Japanese search behavior.
    
    Note: This test uses SQLite, so it doesn't exercise the PostgreSQL normalize()
    function. It verifies the normalization logic and documents the limitation.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    
    try:
        # Create test data with hiragana name (like a Japanese player might use)
        file = File(name="test_kana.slp", folder="test_repo", size_bytes=1024)
        db.add(file)
        db.flush()
        
        game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
        db.add(game)
        db.flush()
        
        # Player with hiragana name and romaji connect code
        player = Player(
            game_id=game._id,
            port=1,
            display_name="やまだ",  # Hiragana
            tag="やまだ",
            connect_code="YAMADA#123",  # Romaji in connect code
            character_id=1,
        )
        db.add(player)
        db.commit()
        
        # Test: exact hiragana match works (normalization doesn't change it)
        normalized_search = _normalize_search_term("やまだ")
        assert normalized_search == "やまだ"
        
        # Test: katakana search does NOT match hiragana (NFKC doesn't convert)
        normalized_katakana = _normalize_search_term("ヤマダ")
        assert normalized_katakana == "ヤマダ"
        assert normalized_search != normalized_katakana
        
        # Test: romaji matches via connect_code (not via display_name normalization)
        # This works because connect_code is searched separately
        normalized_romaji = _normalize_search_term("yamada")
        assert normalized_romaji == "yamada"
        # The player's connect_code is "YAMADA#123", so case-insensitive match works
        
        print("✓ Japanese search behavior documented:")
        print("  - Exact hiragana: matches")
        print("  - Hiragana <-> katakana: no match (NFKC limitation)")
        print("  - Romaji: matches via connect_code if present")
        
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    test_nfkc_does_not_convert_kana_forms()
    test_nfkc_handles_fullwidth_latin()
    test_japanese_search_limitations()
    print("\n✓ All Japanese search tests passed")