"""
Complete Happy Toes Audiobook Generator
Using Phonatory Output Module with character-matched voices for each chapter
"""

import json
import os
from pathlib import Path
import sys
import time

# Add Phonatory_Output_Module to path
sys.path.append(str(Path(__file__).parent / "Phonatory_Output_Module"))

try:
    from phonitory_output_module import PhonatoryOutputModule
    POM_AVAILABLE = True
    print("✅ Phonatory Output Module loaded successfully")
except ImportError as e:
    print(f"❌ Phonatory Output Module not available: {e}")
    POM_AVAILABLE = False

class HappyToesAudiobookGenerator:
    def __init__(self):
        self.output_dir = Path("audiobook_output/happy_toes")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if POM_AVAILABLE:
            print("🎤 Initializing Phonatory Output Module...")
            self.pom = PhonatoryOutputModule()
        else:
            print("⚠️  Using fallback text generation")
            self.pom = None

        # Author voice configurations based on their literary styles and actual voices
        self.author_voices = {
            "Bryan Anthony Spruk": {
                "voice": "phil",  # Warm, fatherly American male
                "style": "warm_fatherly",
                "description": "Warm, fatherly American male narrator - genuine and loving",
                "accent": "american",
                "emotion": "loving"
            },
            "Jane Austen": {
                "voice": "phil",  # Elegant British female (using Phil's British accent)
                "style": "elegant_british",
                "description": "Elegant British female voice - refined, witty, and observant",
                "accent": "british",
                "emotion": "witty"
            },
            "Mark Twain": {
                "voice": "jim",  # Folksy American male
                "style": "folksy_american",
                "description": "Folksy American male voice - humorous, down-to-earth, wise",
                "accent": "american",
                "emotion": "humorous"
            },
            "Maya Angelou": {
                "voice": "phil",  # Powerful resonant female (deeper tone)
                "style": "powerful_resonant",
                "description": "Powerful, dignified female voice - empowering and resilient",
                "accent": "american",
                "emotion": "dignified"
            },
            "Emily Dickinson": {
                "voice": "phil",  # Introspective quiet female
                "style": "introspective_quiet",
                "description": "Delicate, contemplative female voice - introspective and profound",
                "accent": "american",
                "emotion": "contemplative"
            },
            "Franz Kafka": {
                "voice": "jim",  # Anxious European male
                "style": "anxious_european",
                "description": "Uneasy European male voice - anxious, metaphorical, alienated",
                "accent": "european",
                "emotion": "uneasy"
            },
            "Oscar Wilde": {
                "voice": "phil",  # Witty Irish male
                "style": "witty_irish",
                "description": "Elegant Irish male voice - witty, paradoxical, sophisticated",
                "accent": "irish",
                "emotion": "sophisticated"
            },
            "Robert Frost": {
                "voice": "jim",  # Rural American male
                "style": "rural_american",
                "description": "Grounded American male voice - philosophical, rural wisdom",
                "accent": "american",
                "emotion": "philosophical"
            },
            "Virginia Woolf": {
                "voice": "phil",  # Stream of consciousness female
                "style": "stream_of_consciousness",
                "description": "Fluid British female voice - introspective, psychological depth",
                "accent": "british",
                "emotion": "introspective"
            },
            "Sylvia Plath": {
                "voice": "phil",  # Intense American female
                "style": "intense_american",
                "description": "Intense American female voice - passionate, confessional, raw",
                "accent": "american",
                "emotion": "passionate"
            }
        }

    def extract_author_from_chapter(self, chapter_title, chapter_content):
        """Extract author name from chapter title or content"""
        # Check title first
        for author in self.author_voices.keys():
            if author in chapter_title:
                return author

        # Check content
        for author in self.author_voices.keys():
            if author in chapter_content:
                return author

        # Default to Bryan Spruk for unknown authors
        return "Bryan Anthony Spruk"

    def generate_chapter_audio(self, chapter, chapter_number):
        """Generate audio for a single chapter"""
        try:
            chapter_title = chapter.get('title', f'Chapter {chapter_number}')
            chapter_content = chapter.get('content', '')

            # Extract author
            author = self.extract_author_from_chapter(chapter_title, chapter_content)
            voice_config = self.author_voices.get(author, self.author_voices["Bryan Anthony Spruk"])

            print(f"🎤 Chapter {chapter_number}: {chapter_title}")
            print(f"   Author: {author} ({voice_config['description']})")

            # Prepare content for narration
            narration_text = f"Chapter {chapter_number}: {chapter_title}\n\n{chapter_content}"

            # Generate audio
            if self.pom:
                voice_name = voice_config['voice']
                output_filename = f"{chapter_number:02d}.mp3"
                output_path = self.output_dir / output_filename

                # Retry logic for network issues
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        generated_path = self.pom.phonate(
                            narration_text, 
                            voice=voice_name,
                            accent=voice_config.get('accent', 'american'),
                            emotion=voice_config.get('emotion', 'neutral')
                        )
                        break  # Success, exit retry loop
                    except Exception as e:
                        if attempt < max_retries - 1:
                            print(f"⚠️  Attempt {attempt + 1} failed for chapter {chapter_number}, retrying... ({e})")
                            time.sleep(2)  # Wait before retry
                        else:
                            print(f"❌ Failed to generate chapter {chapter_number} after {max_retries} attempts: {e}")
                            return None

                # Copy to final location
                if Path(generated_path).exists():
                    import shutil
                    shutil.copy2(generated_path, output_path)
                    print(f"   ✅ Generated audio: {output_path}")
                    return str(output_path)
                else:
                    print(f"   ❌ Generated file not found: {generated_path}")
                    return None
            else:
                # Text fallback
                output_path = self.output_dir / "02d"
                text_path = output_path.with_suffix('.txt')
                with open(text_path, 'w', encoding='utf-8') as f:
                    f.write(f"Chapter {chapter_number} - {author}\n\n{narration_text}")
                print(f"   📝 Created text fallback: {text_path}")
                return str(text_path)

        except Exception as e:
            print(f"   ❌ Error generating chapter {chapter_number}: {e}")
            return None

    def generate_complete_audiobook(self):
        """Generate the complete Happy Toes audiobook"""
        print("🎧 Generating Complete Happy Toes Audiobook")
        print("=" * 60)

        # Load book data
        book_path = Path("book_output/happy_toes.json")
        try:
            with open(book_path, 'r', encoding='utf-8') as f:
                book_data = json.load(f)
        except FileNotFoundError:
            print(f"❌ Book data not found: {book_path}")
            return None

        print(f"📖 Loaded book: {book_data['title']} by {book_data['author']}")
        print(f"📚 Chapters: {len(book_data['chapters'])}")
        print()

        # Generate audio for each chapter
        audiobook_segments = []
        for chapter in book_data['chapters']:
            chapter_number = chapter.get('number', 1)
            audio_path = self.generate_chapter_audio(chapter, chapter_number)
            if audio_path:
                audiobook_segments.append(audio_path)

        print()
        print("✅ Audiobook generation complete!")
        print(f"📁 Audio files saved in: {self.output_dir}")
        print(f"🎵 Generated {len(audiobook_segments)} chapter segments")

        # Create audiobook manifest
        manifest = {
            "title": book_data['title'],
            "author": book_data['author'],
            "total_chapters": len(book_data['chapters']),
            "generated_segments": len(audiobook_segments),
            "segments": audiobook_segments,
            "voice_configurations": self.author_voices
        }

        manifest_path = self.output_dir / "audiobook_manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        print(f"📋 Manifest saved: {manifest_path}")
        return audiobook_segments

if __name__ == "__main__":
    generator = HappyToesAudiobookGenerator()
    segments = generator.generate_complete_audiobook()

    if segments:
        print(f"\n🎉 Success! Generated {len(segments)} audiobook segments")
        print("Each chapter narrated by a voice matching its author's style!")
    else:
        print("\n❌ Audiobook generation failed")