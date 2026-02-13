"""
Phil & Jim Dandy Podcast Generator
Using Phonatory Output Module for authentic voice synthesis
"""

import os
import re
from pathlib import Path
import sys

# Add Phonatory_Output_Module to path
sys.path.append(str(Path(__file__).parent / "Phonatory_Output_Module"))

try:
    from phonitory_output_module import PhonatoryOutputModule
    POM_AVAILABLE = True
    print("✅ Phonatory Output Module loaded successfully")
except ImportError as e:
    print(f"❌ Phonatory Output Module not available: {e}")
    POM_AVAILABLE = False

class DandyPodcastGenerator:
    def __init__(self):
        self.output_dir = Path("podcast_engine/output/podcasts")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if POM_AVAILABLE:
            print("🎤 Initializing Phonatory Output Module...")
            self.pom = PhonatoryOutputModule()
        else:
            print("⚠️  Using fallback text generation")
            self.pom = None

    def parse_script(self, script_text):
        """Parse the script into segments with speaker identification"""
        segments = []

        # Split by speaker markers
        lines = script_text.strip().split('\n')
        current_speaker = None
        current_text = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for speaker markers
            if line.startswith('**Phil:**') or line.startswith('**PHIL:**'):
                if current_speaker and current_text:
                    segments.append({
                        'speaker': current_speaker,
                        'text': ' '.join(current_text)
                    })
                current_speaker = 'phil'
                current_text = [line.replace('**Phil:**', '').replace('**PHIL:**', '').strip()]
            elif line.startswith('**Jim Dandy:**') or line.startswith('**JIM:**') or line.startswith('**Jim:**'):
                if current_speaker and current_text:
                    segments.append({
                        'speaker': current_speaker,
                        'text': ' '.join(current_text)
                    })
                current_speaker = 'jim'
                current_text = [line.replace('**Jim Dandy:**', '').replace('**Jim:**', '').replace('**JIM:**', '').strip()]
            elif line.startswith('**Both:**'):
                if current_speaker and current_text:
                    segments.append({
                        'speaker': current_speaker,
                        'text': ' '.join(current_text)
                    })
                current_speaker = 'both'
                current_text = [line.replace('**Both:**', '').strip()]
            else:
                # Continue accumulating text for current speaker
                if current_speaker:
                    current_text.append(line)

        # Add the last segment
        if current_speaker and current_text:
            segments.append({
                'speaker': current_speaker,
                'text': ' '.join(current_text)
            })

        return segments

    def generate_voice(self, text, speaker, output_path):
        """Generate voice audio using Phonatory Output Module"""
        try:
            if self.pom:
                # Use phonatory output module
                voice_name = "phil" if speaker == "phil" else "jim"
                generated_path = self.pom.phonate(text, voice=voice_name)
                
                # Copy the generated file to our expected location
                if Path(generated_path).exists():
                    import shutil
                    shutil.copy2(generated_path, output_path)
                    print(f"✅ Generated audio for {speaker}: {output_path}")
                else:
                    # Create text fallback
                    with open(str(output_path) + '.txt', 'w', encoding='utf-8') as f:
                        f.write(f"{speaker}: {text}")
                    print(f"📝 Created text fallback: {output_path}.txt")
            else:
                # Fallback: create text file
                with open(str(output_path) + '.txt', 'w', encoding='utf-8') as f:
                    f.write(f"{speaker}: {text}")
                print(f"📝 Created text fallback: {output_path}.txt")
                
        except Exception as e:
            print(f"❌ Error generating voice for {speaker}: {e}")
            # Create error file
            with open(str(output_path) + '.error', 'w', encoding='utf-8') as f:
                f.write(f"Error generating audio for '{text}': {e}")
            print(f"❌ Created error file: {output_path}.error")

    def generate_podcast(self, script_text, title="phil_jim_goat_intro_outro"):
        """Generate the complete podcast"""
        print("🎙️ Generating Phil & Jim Dandy Podcast...")
        print("Using Coqui TTS with distinct male voices")

        # Parse the script
        segments = self.parse_script(script_text)
        print(f"Parsed {len(segments)} segments")

        # Generate audio for each segment
        audio_segments = []
        for i, segment in enumerate(segments):
            speaker = segment['speaker']
            text = segment['text']

            if not text.strip():
                continue

            output_path = self.output_dir / f"{i:02d}.mp3"
            self.generate_voice(text, speaker, output_path)
            audio_segments.append(str(output_path))

        print(f"Generated {len(audio_segments)} audio segments")
        print(f"Audio files saved in: {self.output_dir}")

        return audio_segments

# The podcast script content
PODCAST_SCRIPT = """
## 🎙️ **Phil & Jim Dandy — INTRO (GOAT episode)**

**Phil:**
Alright folks, saddle up — because today we're not talking hype, we're talking *work*.

**Jim Dandy:**
That's right. No gurus. No glitter. Just a machine that actually earns its keep.

**Phil:**
This is **GOAT** — the *Great Orchestrator of Autonomous Teams*.
Not a chatbot. Not a toy. A system.

**Jim Dandy:**
GOAT doesn't replace you. It lines up your ideas, your content, your projects — and makes them move in the same direction.

**Phil:**
Books. Podcasts. Audio. Knowledge products.
One brain. One pipeline. No chaos.

**Jim Dandy:**
If you've ever thought, *"I've got the ideas, but I'm drowning in execution,"* — this one's for you.

**Phil:**
Grab your coffee, tighten the wrench…

**Both:**
Let's talk GOAT.

---

## 🎙️ **Phil & Jim Dandy — OUTRO (UCM tease for next week)**

**Jim Dandy:**
Alright — if GOAT is the factory floor…

**Phil:**
…then next week, we walk into the *control room*.

**Jim Dandy:**
Because next episode, we're cracking open **UCM** — the **Unified Cognition Module**.

**Phil:**
This isn't automation.
This is *decision-making*.

**Jim Dandy:**
Multiple minds. One verdict.
Logic that argues with itself before it ever talks to you.

**Phil:**
UCM doesn't guess.
It reasons, checks, balances — then speaks.

**Jim Dandy:**
If GOAT is *how work gets done*…

**Phil:**
UCM is *how the thinking gets done right*.

**Jim Dandy:**
Same time next week.

**Phil:**
Bring your questions.

**Both:**
Because next week — we talk UCM.
"""

if __name__ == "__main__":
    generator = DandyPodcastGenerator()
    audio_files = generator.generate_podcast(PODCAST_SCRIPT)
    print("\n✅ Podcast generation complete!")
    print(f"Audio segments: {audio_files}")