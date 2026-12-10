"""
Runtime test: Test both pre-tailwind and current versions with actual HTTP requests.
This will help identify if there's a behavioral difference.
"""
import subprocess
import time
import requests
import json
import os
import sys

def setup_test_env(version_tag, port):
    """Setup test environment for a specific version"""
    print(f"\n=== Setting up {version_tag} on port {port} ===")
    
    # Create a test script that sets up the database and starts the server
    setup_script = f"""
import os
os.environ['DATABASE_URL'] = 'sqlite:///test_{version_tag}.db'
os.environ['PORT'] = '{port}'

from app.db.base import Base
from app.models.file import File
from app.models.game import Game
from app.models.player import Player
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create engine and tables
engine = create_engine(f'sqlite:///test_{version_tag}.db', connect_args={{'check_same_thread': False}})
Base.metadata.create_all(bind=engine)

# Create test data
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = TestingSessionLocal()

try:
    # Create a file
    file = File(name="mechazauber_test.slp", folder="mechazauber_repo", size_bytes=1024)
    db.add(file)
    db.flush()
    
    # Create a game
    game = Game(file_id=file._id, start_time="2026-01-01T00:00:00Z", stage=31)
    db.add(game)
    db.flush()
    
    # Create players with 4-char tags
    player1 = Player(
        game_id=game._id,
        port=1,
        display_name="Mechazuber",
        tag="MECH",
        connect_code="MECHAZUBER#123",
        character_id=2,
    )
    db.add(player1)
    
    player2 = Player(
        game_id=game._id,
        port=2,
        display_name="TestPlayer",
        tag="TEST",
        connect_code="TEST#456",
        character_id=9,
    )
    db.add(player2)
    db.commit()
    
    print(f"✓ Created test data for {version_tag}")
finally:
    db.close()
"""
    
    # Run the setup
    result = subprocess.run(
        [sys.executable, "-c", setup_script],
        cwd="/sandbox/slippi-replay-hosting-server/backend",
        capture_output=True,
        text=True,
        env={**os.environ, 'PYTHONPATH': '/sandbox/slippi-replay-hosting-server/backend'}
    )
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    return f"test_{version_tag}.db"

def test_search_endpoint(base_url, keyword=None, player=None):
    """Test the search endpoint"""
    params = {"limit": 50}
    if keyword:
        params["keyword"] = keyword
    if player:
        params["player"] = player
    
    url = f"{base_url}/api/v1/files/"
    print(f"\nGET {url}")
    print(f"Params: {params}")
    
    try:
        response = requests.get(url, params=params, timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Found {len(data.get('items', []))} results")
            return data
        else:
            print(f"Error: {response.text}")
            return None
    except Exception as e:
        print(f"Request failed: {e}")
        return None

if __name__ == "__main__":
    print("Runtime test for both versions")
    print("=" * 60)
    
    # Setup pre-tailwind
    db1 = setup_test_env("pretailwind", 8001)
    
    # Setup current
    db2 = setup_test_env("current", 8002)
    
    print("\n" + "=" * 60)
    print("Test 1: Keyword search for 'MECH'")
    print("-" * 60)
    
    # This would require actually running the servers
    # For now, let's just document what we would test
    
    print("""
TO COMPLETE RUNTIME TESTING:
1. Start pre-tailwind backend on port 8001 with test_pretailwind.db
2. Start current backend on port 8002 with test_current.db
3. Test keyword search for 'MECH' on both
4. Test player filter for 'MECH' on both
5. Compare results

This will show if there's a behavioral difference in how the two versions handle
4-character tag searches.
""")
