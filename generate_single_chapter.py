"""
Generate Single Chapter for Happy Toes Audiobook
Usage: python generate_single_chapter.py <chapter_number>
"""

import json
import sys
from pathlib import Path
import time

# Import the audiobook generator class directly
from generate_happy_toes_audiobook import HappyToesAudiobookGenerator

def main():
    if len(sys.argv) != 2:
        print("Usage: python generate_single_chapter.py <chapter_number>")
        sys.exit(1)

    try:
        chapter_number = int(sys.argv[1])
    except ValueError:
        print("Chapter number must be an integer")
        sys.exit(1)

    print(f"🎧 Generating Chapter {chapter_number} of Happy Toes Audiobook")
    print("=" * 60)

    # Initialize generator
    generator = HappyToesAudiobookGenerator()

    # Load book data
    book_path = Path("book_output/happy_toes.json")
    try:
        with open(book_path, 'r', encoding='utf-8') as f:
            book_data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Book data not found: {book_path}")
        sys.exit(1)

    # Find the chapter
    target_chapter = None
    for chapter in book_data['chapters']:
        if chapter.get('number') == chapter_number:
            target_chapter = chapter
            break

    if not target_chapter:
        print(f"❌ Chapter {chapter_number} not found in book data")
        sys.exit(1)

    # Generate the chapter
    print(f"📖 Found chapter: {target_chapter['title']}")
    audio_path = generator.generate_chapter_audio(target_chapter, chapter_number)

    if audio_path:
        print(f"✅ Successfully generated: {audio_path}")
    else:
        print(f"❌ Failed to generate chapter {chapter_number}")
        sys.exit(1)

if __name__ == "__main__":
    main()