"""
DemoContentProvider

Generates complete, high-quality, DETERMINISTIC learning adventures without
any external AI API. This is what powers GameVerse AI in DEMO MODE, which is
the default and fully-functional mode of the whole backend.

Curated, hand-authored adventures exist for:
    - Photosynthesis
    - Machine Learning
    - Cybersecurity
    - Data Structures
    - Probability

Any other topic falls back to `_generic_adventure`, a template engine that
still produces a complete 5-chapter adventure with real questions.
"""
import re
from typing import Any, Dict, List, Optional

from app.providers.base import BaseContentProvider

GAMEPLAY_CYCLE = ["EXPLORATION", "COLLECTION", "PUZZLE", "MEMORY", "DIALOGUE", "SCENARIO", "BOSS_CHALLENGE"]


def _extract_topic(prompt: str) -> str:
    """Pull a clean topic name out of a free-text prompt like 'Teach me Machine Learning'."""
    cleaned = prompt.strip()
    patterns = [
        r"^teach me (about )?",
        r"^i want to learn (about )?",
        r"^explain",
        r"^learn (about )?",
        r"^help me understand",
    ]
    for p in patterns:
        cleaned = re.sub(p, "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = cleaned.rstrip("?.! ")
    return cleaned.title() if cleaned else "General Knowledge"


class DemoContentProvider(BaseContentProvider):
    name = "demo"

    def generate_adventure(self, prompt: str, difficulty: str, domain: str, weak_concepts: Optional[List[str]] = None, db_session: Optional[Any] = None) -> Dict[str, Any]:
        topic = _extract_topic(prompt)
        key = topic.lower()

        if "photosynth" in key:
            return self._photosynthesis(difficulty)
        if "machine learn" in key or key == "ml":
            return self._machine_learning(difficulty)
        if "cyber" in key or "security" in key:
            return self._cybersecurity(difficulty)
        if "data structure" in key:
            return self._data_structures(difficulty)
        if "probabilit" in key:
            return self._probability(difficulty)
        if "python" in key or "loop" in key or "programming" in key:
            return self._python(difficulty)

        return self._generic_adventure(topic, difficulty, domain)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _chapter(number, title, story_text, concept, objective, mission, gameplay,
                 world_event, difficulty, questions, xp=100, gameplay_config=None):
        return {
            "chapter_number": number,
            "title": title,
            "story_text": story_text,
            "concept": concept,
            "learning_objective": objective,
            "mission": mission,
            "gameplay_type": gameplay,
            "gameplay_config": gameplay_config or {"type": gameplay, "concept": concept},
            "world_event": world_event,
            "xp_reward": xp,
            "difficulty": difficulty,
            "questions": questions,
        }

    @staticmethod
    def _question(text, options, correct, explanation, hint, concept, difficulty="beginner", xp=100):
        return {
            "question_text": text,
            "options": options,
            "correct_answer": correct,
            "explanation": explanation,
            "hint": hint,
            "difficulty": difficulty,
            "concept": concept,
            "xp_reward": xp,
        }

    # ------------------------------------------------------------------
    # PHOTOSYNTHESIS — "The Lost Forest"
    # ------------------------------------------------------------------
    def _photosynthesis(self, difficulty: str) -> Dict[str, Any]:
        chapters = [
            self._chapter(
                1, "The Sun Crystal",
                "You step into a forest gone gray. The Sun Crystal, ancient source of light "
                "energy, has dimmed. The trees whisper that without light, nothing can grow.",
                "sunlight",
                "Understand that sunlight provides the energy plants need to make food.",
                "Restore the Sun Crystal by proving you understand the role of light energy.",
                "EXPLORATION", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "What is the primary role of sunlight in photosynthesis?",
                    ["A) It provides oxygen directly", "B) It provides the energy that drives the reaction",
                     "C) It cools the leaf down", "D) It has no real role"],
                    "B",
                    "Sunlight supplies the energy that chlorophyll captures and converts into "
                    "chemical energy, powering the entire photosynthesis process.",
                    "Think about what plants need before they can even start making food.",
                    "sunlight",
                )],
            ),
            self._chapter(
                2, "The Green Guardian",
                "Deep in the canopy you meet the Green Guardian, a spirit made of chlorophyll. "
                "She explains that she is the one who actually captures the sunlight's energy.",
                "chlorophyll",
                "Learn that chlorophyll is the pigment that absorbs light energy inside chloroplasts.",
                "Help the Green Guardian collect scattered chlorophyll pigment across the grove.",
                "COLLECTION", "FOREST_RESTORED", "beginner",
                [self._question(
                    "Which pigment absorbs light energy for photosynthesis?",
                    ["A) Melanin", "B) Hemoglobin", "C) Chlorophyll", "D) Keratin"],
                    "C",
                    "Chlorophyll, found in chloroplasts, absorbs light (mostly red and blue "
                    "wavelengths) and reflects green, which is why plants look green.",
                    "It's the pigment that gives leaves their color.",
                    "chlorophyll",
                )],
            ),
            self._chapter(
                3, "Carbon Valley",
                "The valley air feels thin. Ancient stone tablets describe a gas the plants "
                "breathe in through tiny pores to build their food.",
                "carbon dioxide",
                "Understand that plants absorb CO2 from the air as a raw material for photosynthesis.",
                "Solve the stomata puzzle to let carbon dioxide flow back into the valley.",
                "PUZZLE", "RIVER_FLOWING", "beginner",
                [self._question(
                    "Where does the carbon dioxide used in photosynthesis mainly enter the plant?",
                    ["A) Through the roots", "B) Through stomata in the leaves",
                     "C) Through the flowers", "D) It is produced internally"],
                    "B",
                    "CO2 enters through tiny pores called stomata, usually on the underside of "
                    "leaves, and combines with water to build glucose.",
                    "Look for tiny pores on the leaf surface.",
                    "carbon dioxide",
                )],
            ),
            self._chapter(
                4, "The Water Cavern",
                "Underground, a cavern of glowing water shows how roots pull moisture upward, "
                "carrying it all the way to the leaves.",
                "water",
                "Understand water's role as a raw material and electron source in photosynthesis.",
                "Guide the water molecules from root to leaf through the cavern's channels.",
                "MEMORY", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What happens to water molecules during the light reactions of photosynthesis?",
                    ["A) They are frozen", "B) They are split, releasing oxygen",
                     "C) They evaporate uselessly", "D) They turn into carbon dioxide"],
                    "B",
                    "Water molecules are split (photolysis) during the light reactions, "
                    "releasing electrons, hydrogen ions, and oxygen as a byproduct.",
                    "This step is also where the oxygen we breathe comes from.",
                    "water",
                )],
            ),
            self._chapter(
                5, "The Ecosystem Core",
                "At the heart of the forest lies the Ecosystem Core, where sunlight, "
                "chlorophyll, carbon dioxide, and water must unite to write the final formula.",
                "complete photosynthesis process",
                "Synthesize all four components into the full photosynthesis equation.",
                "Activate the Ecosystem Core by assembling the complete process correctly.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "Which equation best summarizes photosynthesis?",
                    ["A) 6CO2 + 6H2O + light -> C6H12O6 + 6O2", "B) C6H12O6 + 6O2 -> 6CO2 + 6H2O",
                     "C) 6O2 + light -> 6CO2", "D) H2O -> H2 + O2"],
                    "A",
                    "Photosynthesis converts carbon dioxide and water into glucose and oxygen "
                    "using light energy: 6CO2 + 6H2O + light -> C6H12O6 + 6O2.",
                    "Remember: inputs are CO2, water and light; outputs are sugar and oxygen.",
                    "complete photosynthesis process", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "Photosynthesis mainly takes place in which cell structure?",
                    ["A) Mitochondria", "B) Nucleus", "C) Chloroplast", "D) Ribosome"],
                    "C", "Chloroplasts contain chlorophyll and are the site of photosynthesis.",
                    "It's named similarly to the green pigment.", "complete photosynthesis process",
                    "advanced", 125,
                ),
                self._question(
                    "What is released as a byproduct of photosynthesis that most organisms need to breathe?",
                    ["A) Carbon dioxide", "B) Oxygen", "C) Nitrogen", "D) Methane"],
                    "B", "Oxygen is released when water molecules are split during the light reactions.",
                    "It's what fills the air and keeps animals alive.", "water", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "The Lost Forest",
            "topic": "Photosynthesis",
            "description": "Restore a dying forest by mastering the science of photosynthesis.",
            "world_name": "The Lost Forest",
            "story_preview": "The forest has lost its source of energy. Your mission is to "
                              "restore the ecosystem by understanding photosynthesis.",
            "opening_scene": "A once-vibrant forest now stands gray and silent. Only a "
                              "spark of knowledge can bring it back to life.",
            "ending_scene": "Light floods the canopy once more. The forest breathes again, "
                             "alive with the energy you helped restore.",
            "learning_objectives": [
                "Explain the role of sunlight in photosynthesis",
                "Identify chlorophyll's function in capturing light energy",
                "Describe how carbon dioxide and water are used as raw materials",
                "State the complete photosynthesis equation",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # MACHINE LEARNING — "Neural Nexus"
    # ------------------------------------------------------------------
    def _machine_learning(self, difficulty: str) -> Dict[str, Any]:
        # Chapter 1 HOTSPOT: click the "Training Data" region in a data split diagram
        data_vault_hotspot = {
            "id": "ml_data_vault",
            "title": "The Data Vault",
            "instruction": "Click the region that represents Training Data.",
            "background": "server_rack_network",
            "hotspots": [
                {
                    "id": "training_data",
                    "x": 200,
                    "y": 265,
                    "width": 180,
                    "height": 200,
                    "correct": True,
                    "feedback": "Correct! Training data is the large portion used to teach the model."
                },
                {
                    "id": "validation_data",
                    "x": 360,
                    "y": 265,
                    "width": 120,
                    "height": 200,
                    "correct": False,
                    "feedback": "This is validation data — used to tune the model, not train it."
                },
                {
                    "id": "test_data",
                    "x": 520,
                    "y": 265,
                    "width": 100,
                    "height": 200,
                    "correct": False,
                    "feedback": "This is test data — used only for final evaluation after training."
                }
            ],
            "xpReward": 75,
            "successMessage": "Correct! Training data is the large portion the model actually learns from.",
            "correctAnswer": "B"
        }
        chapters = [
            self._chapter(
                1, "The Data Vault",
                "You arrive at the Data Vault, a sprawling archive of examples: images, "
                "numbers, and labels waiting to teach a machine how to think.",
                "data",
                "Understand that data (examples) is the foundation every ML model learns from.",
                "Click the Training Data region inside the Vault.",
                "HOTSPOT", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "What does a machine learning model primarily learn from?",
                    ["A) Pre-written rules only", "B) Data / examples", "C) Random guessing", "D) The internet's mood"],
                    "B",
                    "Machine learning models learn patterns by analyzing data — examples that "
                    "show input-output relationships — rather than being explicitly programmed with rules.",
                    "Think about what you'd need to show a computer many examples of.",
                    "data",
                )],
                xp=75,
                gameplay_config=data_vault_hotspot
            ),
            self._chapter(
                2, "Feature Factory",
                "Inside the Feature Factory, raw data is transformed into meaningful "
                "characteristics — features — that a model can actually use.",
                "features",
                "Understand that features are the measurable properties used to make predictions.",
                "Assemble the correct features on the factory conveyor belt.",
                "COLLECTION", "FOREST_RESTORED", "beginner",
                [self._question(
                    "In a model that predicts house prices, which of these is a 'feature'?",
                    ["A) The final predicted price", "B) Square footage of the house",
                     "C) The model's accuracy score", "D) The programming language used"],
                    "B",
                    "Features are the input variables (like square footage, location, or "
                    "number of rooms) used to make a prediction.",
                    "A feature is an input to the model, not its output.",
                    "features",
                )],
            ),
            self._chapter(
                3, "Training Grounds",
                "On the Training Grounds, a young model practices over and over, adjusting "
                "itself each time it makes a mistake, slowly getting better.",
                "model training",
                "Understand that training is the iterative process of adjusting a model to reduce error.",
                "Guide the model through training rounds until its error shrinks.",
                "PUZZLE", "RIVER_FLOWING", "beginner",
                [self._question(
                    "What happens during the training process of a machine learning model?",
                    ["A) The model memorizes the internet", "B) The model's internal parameters are "
                     "adjusted to reduce prediction error", "C) The dataset is deleted",
                     "D) The model stops learning immediately"],
                    "B",
                    "During training, the model repeatedly compares its predictions to the true "
                    "answers and adjusts its internal parameters (weights) to reduce error.",
                    "Think about practice and gradual improvement.",
                    "model training",
                )],
            ),
            self._chapter(
                4, "Prediction District",
                "In the Prediction District, the trained model finally faces new, unseen "
                "data and must make its best guess.",
                "predictions",
                "Understand that a trained model applies learned patterns to make predictions on new data.",
                "Use the trained model to correctly predict outcomes for new citizens of the district.",
                "DIALOGUE", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What is a 'prediction' in machine learning?",
                    ["A) The raw training data", "B) The model's output/estimate for new input data",
                     "C) A bug in the code", "D) The accuracy metric"],
                    "B",
                    "A prediction is the model's output — its estimate or classification — "
                    "when given new input data it hasn't seen during training.",
                    "It's what the model produces after training, given new input.",
                    "predictions",
                )],
            ),
            self._chapter(
                5, "The Overfitting Fortress",
                "A fortress looms — the model inside memorized its training data too well "
                "and now fails on anything new. You must teach it to generalize.",
                "overfitting/generalization",
                "Understand overfitting and why generalization to new data matters.",
                "Defeat the Overfitting Fortress by identifying signs of poor generalization.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "A model scores 99% on training data but only 55% on new data. What is happening?",
                    ["A) Underfitting", "B) Perfect generalization", "C) Overfitting", "D) Data leakage only"],
                    "C",
                    "This is a classic sign of overfitting: the model memorized the training "
                    "data instead of learning patterns that generalize to new, unseen data.",
                    "The model does great on data it has seen but poorly on new data — that's a giveaway.",
                    "overfitting/generalization", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "Which best describes 'features' in a machine learning model?",
                    ["A) The output labels", "B) Input variables used to make predictions",
                     "C) The training algorithm", "D) The evaluation metric"],
                    "B", "Features are the input variables the model uses to learn and predict.",
                    "They're the inputs, not the answer.", "features", "advanced", 125,
                ),
                self._question(
                    "Why is generalization important for a machine learning model?",
                    ["A) So it performs well only on training data",
                     "B) So it performs well on new, unseen data",
                     "C) So it can be deleted safely", "D) It isn't important"],
                    "B", "Generalization means the model performs well on new data it hasn't "
                    "seen before, which is the real goal of machine learning.",
                    "Think about what makes a model actually useful in the real world.",
                    "overfitting/generalization", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "Neural Nexus",
            "topic": "Machine Learning",
            "description": "Journey through the Neural Nexus to master how machines learn from data.",
            "world_name": "Neural Nexus",
            "story_preview": "A newly-born AI has lost its ability to learn. Your mission is "
                              "to guide it through the Nexus, restoring its understanding of "
                              "data, features, training, and prediction.",
            "opening_scene": "Sparks flicker across broken circuits. Somewhere inside the "
                              "Nexus, a mind waits to learn again.",
            "ending_scene": "The Nexus hums to life, its model finally able to learn, "
                             "predict, and generalize on its own.",
            "learning_objectives": [
                "Explain the role of data in machine learning",
                "Identify what a feature is",
                "Describe the training process",
                "Explain what predictions are",
                "Recognize overfitting and the importance of generalization",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # PYTHON — "The Code Kingdom"
    # ------------------------------------------------------------------
    def _python(self, difficulty: str) -> Dict[str, Any]:
        # Chapter 1: HOTSPOT — click the correct for-loop in the code editor
        loop_hotspot_config = {
            "id": "python_loop_editor",
            "title": "Python Loops",
            "instruction": "Click the line that correctly creates a loop repeating 5 times.",
            "background": "code_editor_python",
            "hotspots": [
                {
                    "id": "correct_loop",
                    "x": 310,
                    "y": 185,
                    "width": 320,
                    "height": 26,
                    "correct": True,
                    "feedback": "Correct! for i in range(5): repeats the block exactly 5 times."
                },
                {
                    "id": "wrong_while",
                    "x": 310,
                    "y": 233,
                    "width": 320,
                    "height": 26,
                    "correct": False,
                    "feedback": "Close! while True: loops forever — it never stops on its own."
                },
                {
                    "id": "wrong_print",
                    "x": 310,
                    "y": 281,
                    "width": 320,
                    "height": 26,
                    "correct": False,
                    "feedback": "print() outputs text but doesn't create a loop."
                },
                {
                    "id": "wrong_def",
                    "x": 310,
                    "y": 329,
                    "width": 320,
                    "height": 26,
                    "correct": False,
                    "feedback": "def defines a function, not a loop."
                }
            ],
            "xpReward": 75,
            "successMessage": "Correct! for i in range(5): repeats the block exactly 5 times.",
            "correctAnswer": "A"
        }
        chapters = [
            self._chapter(
                1, "The Loop Gate",
                "The Code Kingdom's gate is sealed by a repeating lock. Only someone who "
                "truly understands loops — instructions that repeat — can open it.",
                "for loops",
                "Understand that a for loop repeats a block of code a fixed number of times.",
                "Click the line of code that correctly loops 5 times to open the gate.",
                "HOTSPOT", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "What does for i in range(5): do?",
                    ["A) Runs the indented block exactly 5 times", "B) Runs forever",
                     "C) Defines a function called range", "D) Prints the number 5"],
                    "A",
                    "range(5) generates the sequence 0,1,2,3,4 — five values — so the "
                    "indented block executes exactly 5 times.",
                    "Count how many values range(5) produces.",
                    "for loops",
                    xp=75
                )],
                xp=75,
                gameplay_config=loop_hotspot_config
            ),
            self._chapter(
                2, "The While Watchtower",
                "High in the Watchtower, a guard repeats his patrol as long as the "
                "drawbridge is down. This is the while loop: repeat while a condition is true.",
                "while loops",
                "Understand that a while loop repeats as long as its condition remains True.",
                "Help the guard decide when to stop patrolling.",
                "PUZZLE", "FOREST_RESTORED", "beginner",
                [self._question(
                    "When does a while loop stop executing?",
                    ["A) After exactly 10 iterations", "B) When its condition becomes False",
                     "C) When you press Escape", "D) Immediately"],
                    "B",
                    "A while loop keeps repeating its body as long as the condition evaluates "
                    "to True. When the condition becomes False, the loop exits.",
                    "Think about what changes each iteration that might stop the loop.",
                    "while loops",
                )],
            ),
            self._chapter(
                3, "The Break Bridge",
                "A troll blocks the bridge, demanding you exit early from a loop before "
                "it naturally finishes. The 'break' statement is your key.",
                "break and continue",
                "Understand how break exits a loop early and continue skips an iteration.",
                "Use break to cross the bridge without completing all loop iterations.",
                "MEMORY", "RIVER_FLOWING", "beginner",
                [self._question(
                    "What does the break statement do inside a loop?",
                    ["A) Skips the current iteration and continues the loop",
                     "B) Immediately exits the loop entirely",
                     "C) Pauses the loop for 1 second",
                     "D) Resets the loop counter to zero"],
                    "B",
                    "break immediately terminates the loop and execution continues with "
                    "the statement after the loop.",
                    "Think about breaking out of something completely.",
                    "break and continue",
                )],
            ),
            self._chapter(
                4, "The List Library",
                "The Library holds a list of magical scrolls. Iterating over a list — "
                "'for item in my_list' — is one of Python's most powerful patterns.",
                "iterating over lists",
                "Understand how to iterate over a list using a for loop.",
                "Read every scroll in the Library by iterating over the list.",
                "COLLECTION", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What does 'for item in [1, 2, 3]:' do?",
                    ["A) Creates a list with one element",
                     "B) Visits each element 1, 2, 3 in turn",
                     "C) Checks if [1,2,3] contains 'item'",
                     "D) Raises an error"],
                    "B",
                    "This for loop iterates over the list [1, 2, 3], assigning each value "
                    "to 'item' in turn: first 1, then 2, then 3.",
                    "Think of 'for item in list' as 'for each item in the list'.",
                    "iterating over lists",
                )],
            ),
            self._chapter(
                5, "The Recursion Summit",
                "At the summit, advanced loops transcend into functions that call "
                "themselves — recursion. Only the most skilled coders dare ascend.",
                "nested loops and comprehensions",
                "Understand nested loops and the concept of list comprehensions.",
                "Complete the Summit challenge using nested loop knowledge.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "What does [x*2 for x in range(4)] produce?",
                    ["A) [0, 2, 4, 6]", "B) [1, 2, 3, 4]",
                     "C) [2, 4, 6, 8]", "D) [0, 1, 2, 3]"],
                    "A",
                    "range(4) gives 0,1,2,3. Multiplying each by 2 gives 0,2,4,6. "
                    "This is a list comprehension — a concise loop that builds a new list.",
                    "Apply x*2 to each value: 0*2=0, 1*2=2, 2*2=4, 3*2=6.",
                    "nested loops and comprehensions", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "Which loop is best when you know exactly how many times to repeat?",
                    ["A) while loop", "B) for loop with range()",
                     "C) recursion only", "D) No loop needed"],
                    "B",
                    "When the number of iterations is known in advance, for i in range(n) "
                    "is the idiomatic Pythonic choice.",
                    "Think about which loop type matches a fixed repeat count.",
                    "for loops", "advanced", 125,
                ),
                self._question(
                    "What is the output of: for i in range(3): print(i)",
                    ["A) 1 2 3", "B) 0 1 2", "C) 0 1 2 3", "D) Nothing"],
                    "B",
                    "range(3) yields 0, 1, 2 (three values, starting from 0). "
                    "So the loop prints 0, then 1, then 2.",
                    "range(n) starts at 0 and goes up to — but not including — n.",
                    "for loops", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "The Code Kingdom",
            "topic": "Python Loops",
            "description": "Journey through the Code Kingdom to master Python loops and iteration.",
            "world_name": "The Code Kingdom",
            "story_preview": "The Code Kingdom is trapped in an infinite loop — nothing moves forward. "
                              "Only a master of Python loops can restore the flow of time "
                              "and free the kingdom.",
            "opening_scene": "Lines of unfinished code scroll across glowing terminals as the "
                              "kingdom's systems spin endlessly, waiting for the right loop.",
            "ending_scene": "The loops complete perfectly. The Code Kingdom's gears turn "
                             "exactly as designed — not too few times, not forever.",
            "learning_objectives": [
                "Write a for loop using range()",
                "Write a while loop with a condition",
                "Use break and continue inside loops",
                "Iterate over a list with a for loop",
                "Understand list comprehensions",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # CYBERSECURITY — "Cyber City"
    # ------------------------------------------------------------------
    def _cybersecurity(self, difficulty: str) -> Dict[str, Any]:
        hotspot_config = {
            "id": "cyber_phishing_email",
            "title": "Cybersecurity Mission",
            "instruction": "Click the suspicious link.",
            "background": "email_mockup",
            "hotspots": [
                {
                    "id": "suspicious_link",
                    "x": 360,
                    "y": 360,
                    "width": 240,
                    "height": 36,
                    "correct": True,
                    "feedback": "Excellent! You spotted the phishing attempt."
                },
                {
                    "id": "wrong_sender",
                    "x": 360,
                    "y": 170,
                    "width": 520,
                    "height": 24,
                    "correct": False,
                    "feedback": "Not quite. Look carefully at the email."
                },
                {
                    "id": "wrong_subject",
                    "x": 360,
                    "y": 215,
                    "width": 520,
                    "height": 24,
                    "correct": False,
                    "feedback": "Not quite. Look carefully at the email."
                },
                {
                    "id": "wrong_body",
                    "x": 360,
                    "y": 270,
                    "width": 520,
                    "height": 70,
                    "correct": False,
                    "feedback": "Not quite. Look carefully at the email."
                }
            ],
            "xpReward": 50,
            "successMessage": "Excellent! You spotted the phishing attempt.",
            "correctAnswer": "B"
        }
        chapters = [
            self._chapter(
                1, "Cybersecurity Mission",
                "Cyber City's back alleys are full of deceptive messages pretending to be "
                "from trusted banks and friends, trying to steal your credentials.",
                "phishing",
                "Recognize phishing attempts and their common warning signs.",
                "Click the suspicious link.",
                "HOTSPOT", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "Which of these is a classic sign of a phishing email?",
                    ["A) It's from a known coworker with no links", "B) Urgent request to click a "
                     "link and 'verify your account immediately'", "C) It has no attachments",
                     "D) It was sent during business hours"],
                    "B",
                    "Phishing emails often create urgency and pressure you to click a link or "
                    "reveal credentials quickly, bypassing careful judgment.",
                    "Think about what tactic scammers use to make you act without thinking.",
                    "phishing",
                    xp=50
                )],
                xp=50,
                gameplay_config=hotspot_config
            ),
            self._chapter(
                2, "Password Fortress",
                "The Password Fortress protects the city's vaults. Weak passwords are "
                "cracked in seconds; strong ones hold the gates.",
                "password security",
                "Understand what makes a password strong and secure.",
                "Reinforce the fortress gates by choosing the strongest password.",
                "PUZZLE", "FOREST_RESTORED", "beginner",
                [self._question(
                    "Which password is the strongest?",
                    ["A) password123", "B) 123456", "C) Tr0ub4dor&Kite!92", "D) qwerty"],
                    "C",
                    "Strong passwords combine length, unpredictability, upper/lowercase letters, "
                    "numbers, and symbols — avoiding common words and patterns.",
                    "Look for length, randomness, and mixed character types.",
                    "password security",
                )],
            ),
            self._chapter(
                3, "MFA Station",
                "At the MFA Station, citizens learn that a password alone isn't enough — a "
                "second layer of proof keeps intruders out even if a password leaks.",
                "multi-factor authentication",
                "Understand why multi-factor authentication adds critical security.",
                "Activate the second authentication layer to protect the station.",
                "MEMORY", "RIVER_FLOWING", "beginner",
                [self._question(
                    "What is the main benefit of multi-factor authentication (MFA)?",
                    ["A) It makes login slower for no reason", "B) It adds a second layer of proof, "
                     "so a leaked password alone can't grant access", "C) It replaces the need for "
                     "passwords entirely", "D) It only works on mobile devices"],
                    "B",
                    "MFA requires a second factor (like a code sent to your phone), so even "
                    "if a password is stolen, attackers still can't log in.",
                    "Think about 'something you know' plus 'something you have'.",
                    "multi-factor authentication",
                )],
            ),
            self._chapter(
                4, "Malware Lab",
                "In the Malware Lab, dangerous programs disguise themselves as helpful "
                "tools, waiting for someone to run them.",
                "malware",
                "Recognize types of malware and how it typically spreads.",
                "Identify the malware hidden among safe software downloads.",
                "COLLECTION", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What best describes 'malware'?",
                    ["A) A firewall setting", "B) Software designed to harm, exploit, or gain "
                     "unauthorized access to systems", "C) A type of strong password",
                     "D) A backup file format"],
                    "B",
                    "Malware is malicious software — including viruses, ransomware, and "
                    "trojans — designed to damage or gain unauthorized access to systems.",
                    "The word itself is a blend of 'malicious' and 'software'.",
                    "malware",
                )],
            ),
            self._chapter(
                5, "Security Command Center",
                "At the Security Command Center, all lessons converge: phishing awareness, "
                "strong passwords, MFA, and malware defense combine into one strategy.",
                "integrated cybersecurity practices",
                "Synthesize all cybersecurity concepts into a complete defense strategy.",
                "Defend the Command Center by applying every lesson learned.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "You receive an urgent email asking you to reset your password via a link. What's the safest action?",
                    ["A) Click the link immediately", "B) Reply with your current password",
                     "C) Verify independently by going directly to the official site, not the "
                     "emailed link", "D) Forward it to friends"],
                    "C",
                    "The safest approach is to independently verify by navigating to the "
                    "official website directly, never trusting embedded links in unsolicited "
                    "urgent emails.",
                    "Never trust a link in an unexpected urgent message — go direct instead.",
                    "integrated cybersecurity practices", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "Why should you avoid reusing the same password across multiple sites?",
                    ["A) It makes typing faster", "B) If one site is breached, all your other "
                     "accounts become vulnerable too", "C) Websites forbid it technically",
                     "D) It has no real risk"],
                    "B", "Password reuse means a single data breach can compromise many of "
                    "your accounts at once.",
                    "Think about what happens when one site's database leaks.", "password security",
                    "advanced", 125,
                ),
                self._question(
                    "Which combination provides the strongest account protection?",
                    ["A) A weak password with no MFA", "B) A strong unique password plus MFA",
                     "C) Sharing your password with a trusted friend",
                     "D) Writing your password on a sticky note"],
                    "B", "Combining a strong, unique password with multi-factor authentication "
                    "provides layered, much stronger protection.",
                    "Layered defense beats any single measure alone.",
                    "multi-factor authentication", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "Cyber City",
            "topic": "Cybersecurity",
            "description": "Defend Cyber City from digital threats while mastering core security practices.",
            "world_name": "Cyber City",
            "story_preview": "Cyber City is under quiet siege from phishing scams, weak "
                              "passwords, and hidden malware. Your mission is to master "
                              "cybersecurity fundamentals and defend the city.",
            "opening_scene": "Neon lights flicker as alerts scroll across every screen in "
                              "the city — something is trying to get in.",
            "ending_scene": "The Command Center's shields hold strong. Cyber City stands "
                             "secure, its defenses now understood and mastered.",
            "learning_objectives": [
                "Recognize phishing attempts",
                "Create strong passwords",
                "Understand multi-factor authentication",
                "Identify malware",
                "Apply integrated cybersecurity best practices",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # DATA STRUCTURES — "The Archive of Structures"
    # ------------------------------------------------------------------
    def _data_structures(self, difficulty: str) -> Dict[str, Any]:
        chapters = [
            self._chapter(
                1, "The Array Hallway",
                "A long hallway of numbered chambers stretches before you — each one "
                "holding an item, accessible instantly if you know its number.",
                "arrays",
                "Understand that arrays store elements in contiguous, indexed slots for fast access.",
                "Navigate the hallway using index numbers to retrieve the right item.",
                "EXPLORATION", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "What is a key advantage of an array?",
                    ["A) Elements can be accessed instantly by index", "B) It automatically sorts itself",
                     "C) It never has a fixed size", "D) It cannot store numbers"],
                    "A",
                    "Arrays store elements in contiguous memory, allowing constant-time O(1) "
                    "access to any element via its index.",
                    "Think about what the numbered chambers let you do instantly.",
                    "arrays",
                )],
            ),
            self._chapter(
                2, "The Stack Tower",
                "A tower where you may only ever place or remove a block from the top — "
                "last one placed, first one removed.",
                "stacks",
                "Understand the Last-In-First-Out (LIFO) principle of stacks.",
                "Climb the tower by correctly pushing and popping blocks.",
                "PUZZLE", "FOREST_RESTORED", "beginner",
                [self._question(
                    "A stack follows which principle?",
                    ["A) First-In-First-Out (FIFO)", "B) Last-In-First-Out (LIFO)",
                     "C) Random access", "D) Sorted order always"],
                    "B",
                    "Stacks follow LIFO: the last element pushed onto the stack is the first "
                    "one popped off, like a stack of plates.",
                    "Think about the last block you added to the tower.",
                    "stacks",
                )],
            ),
            self._chapter(
                3, "The Queue Canal",
                "Boats enter the canal from one end and exit from the other, always in the "
                "order they arrived.",
                "queues",
                "Understand the First-In-First-Out (FIFO) principle of queues.",
                "Guide the boats through the canal in correct arrival order.",
                "MEMORY", "RIVER_FLOWING", "beginner",
                [self._question(
                    "A queue follows which principle?",
                    ["A) Last-In-First-Out (LIFO)", "B) First-In-First-Out (FIFO)",
                     "C) Random removal", "D) Only sorted insertion"],
                    "B",
                    "Queues follow FIFO: the first element added is the first one removed, "
                    "just like people waiting in line.",
                    "Think about which boat entered the canal first.",
                    "queues",
                )],
            ),
            self._chapter(
                4, "The Linked List Bridge",
                "A bridge made of connected planks — each plank only knows the location of "
                "the next one, forming a chain across the chasm.",
                "linked lists",
                "Understand that linked lists connect nodes via pointers rather than fixed indices.",
                "Cross the bridge by following each node's pointer to the next.",
                "COLLECTION", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What distinguishes a linked list from an array?",
                    ["A) Linked lists use pointers to connect nodes instead of contiguous indexed memory",
                     "B) Linked lists cannot be traversed", "C) Arrays use pointers, linked lists don't",
                     "D) There is no difference"],
                    "A",
                    "Linked lists consist of nodes connected via pointers, allowing flexible "
                    "insertion/removal, unlike the contiguous indexed memory of arrays.",
                    "Think about how each plank only 'knows' the next plank.",
                    "linked lists",
                )],
            ),
            self._chapter(
                5, "The Tree & Graph Summit",
                "At the summit, structures branch outward like trees and connect in complex "
                "webs like graphs, mapping relationships between everything you've learned.",
                "trees and graphs",
                "Synthesize understanding of hierarchical (tree) and networked (graph) structures.",
                "Reach the summit by correctly mapping the relationships in the final structure.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "What is a key structural difference between a tree and a general graph?",
                    ["A) A tree has no cycles and one path between any two nodes; graphs can have cycles",
                     "B) Graphs must always be sorted", "C) Trees allow cycles but graphs cannot",
                     "D) There is no difference"],
                    "A",
                    "A tree is a special type of graph with no cycles and exactly one path "
                    "between any two nodes, while general graphs may contain cycles and "
                    "multiple paths.",
                    "Think about whether you can loop back to where you started.",
                    "trees and graphs", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "Which data structure is best for implementing 'undo' functionality?",
                    ["A) Queue", "B) Stack", "C) Array only", "D) Graph"],
                    "B", "A stack's LIFO behavior naturally matches undo functionality — the "
                    "most recent action is undone first.",
                    "Think about which structure removes the most recent item first.",
                    "stacks", "advanced", 125,
                ),
                self._question(
                    "Which data structure is best for implementing a print job queue?",
                    ["A) Stack", "B) Queue", "C) Tree", "D) Linked List only, unordered"],
                    "B", "A queue's FIFO order ensures print jobs are processed in the order "
                    "they were submitted.",
                    "Think about fairness — first come, first served.",
                    "queues", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "The Archive of Structures",
            "topic": "Data Structures",
            "description": "Explore the Archive of Structures to master how data is organized and accessed.",
            "world_name": "The Archive of Structures",
            "story_preview": "The Archive's foundations are crumbling. Your mission is to "
                              "restore order by mastering arrays, stacks, queues, linked "
                              "lists, and trees & graphs.",
            "opening_scene": "Endless shelves of unordered data stretch into darkness, "
                              "waiting for structure.",
            "ending_scene": "The Archive hums with organized precision, every structure now "
                             "in perfect order.",
            "learning_objectives": [
                "Explain how arrays provide indexed access",
                "Describe the LIFO principle of stacks",
                "Describe the FIFO principle of queues",
                "Explain how linked lists connect nodes",
                "Differentiate trees and graphs",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # PROBABILITY — "The Chance Chronicles"
    # ------------------------------------------------------------------
    def _probability(self, difficulty: str) -> Dict[str, Any]:
        chapters = [
            self._chapter(
                1, "The Coin Flip Caverns",
                "In these caverns, ancient coin-flip machines demonstrate the most basic "
                "idea of chance: outcomes that are equally likely.",
                "basic probability",
                "Understand probability as the likelihood of an outcome, expressed 0 to 1.",
                "Calculate the odds of the caverns' coin-flip trials.",
                "EXPLORATION", "SUN_CRYSTAL_ACTIVATED", "beginner",
                [self._question(
                    "What is the probability of flipping heads on a fair coin?",
                    ["A) 0", "B) 0.25", "C) 0.5", "D) 1"],
                    "C",
                    "A fair coin has two equally likely outcomes, so P(heads) = 1/2 = 0.5.",
                    "There are two equally likely outcomes.",
                    "basic probability",
                )],
            ),
            self._chapter(
                2, "The Dice Den",
                "Rows of glowing dice line the Den, each roll a lesson in counting favorable "
                "outcomes over total outcomes.",
                "sample space",
                "Understand the concept of sample space — all possible outcomes.",
                "Determine the full sample space of the Den's six-sided dice.",
                "PUZZLE", "FOREST_RESTORED", "beginner",
                [self._question(
                    "What is the probability of rolling a 4 on a fair six-sided die?",
                    ["A) 1/6", "B) 1/4", "C) 1/2", "D) 4/6"],
                    "A",
                    "A six-sided die has 6 equally likely outcomes in its sample space, so "
                    "P(rolling a 4) = 1/6.",
                    "Count all possible outcomes on the die first.",
                    "sample space",
                )],
            ),
            self._chapter(
                3, "Independent Islands",
                "Two islands stand apart, connected by nothing — proving that what happens "
                "on one has no effect on the other.",
                "independent events",
                "Understand independent events and how to calculate their combined probability.",
                "Prove independence by calculating the combined probability of island events.",
                "SCENARIO", "RIVER_FLOWING", "beginner",
                [self._question(
                    "If two events are independent, how do you find the probability both occur?",
                    ["A) Add their probabilities", "B) Multiply their probabilities",
                     "C) Subtract one from the other", "D) They can't both occur"],
                    "B",
                    "For independent events, P(A and B) = P(A) x P(B), since one event's "
                    "outcome doesn't affect the other's.",
                    "Think about combining two separate, unrelated chances.",
                    "independent events",
                )],
            ),
            self._chapter(
                4, "The Conditional Corridor",
                "This corridor twists based on prior events — some doors only open if "
                "another door already did, revealing conditional probability.",
                "conditional probability",
                "Understand how probability changes when given prior information.",
                "Navigate corridor doors that only open under specific prior conditions.",
                "MEMORY", "CITY_REPAIRED", "beginner",
                [self._question(
                    "What does P(A|B) represent?",
                    ["A) The probability of A and B never happening", "B) The probability of A "
                     "occurring given that B has already occurred", "C) The probability of B alone",
                     "D) The sum of A and B's probabilities"],
                    "B",
                    "P(A|B) is conditional probability: the probability that event A occurs, "
                    "given that event B has already occurred.",
                    "The vertical bar means 'given that'.",
                    "conditional probability",
                )],
            ),
            self._chapter(
                5, "The Distribution Observatory",
                "At the Observatory, all the scattered chances you've learned line up into "
                "a full distribution — a map of every possible outcome and its likelihood.",
                "probability distributions",
                "Synthesize probability concepts into understanding a full probability distribution.",
                "Chart the complete distribution to activate the Observatory's telescope.",
                "BOSS_CHALLENGE", "PORTAL_OPENED", "intermediate",
                [self._question(
                    "What must be true about all probabilities in a valid probability distribution?",
                    ["A) They must sum to 1", "B) They must sum to 0", "C) Each must be greater than 1",
                     "D) They must all be equal"],
                    "A",
                    "In a valid probability distribution, the probabilities of all possible "
                    "outcomes must sum to exactly 1 (100%).",
                    "Think about covering every possible outcome completely.",
                    "probability distributions", "advanced", 150,
                )],
            ),
        ]
        final_challenge = {
            "questions": [
                self._question(
                    "You roll two fair dice. What is the probability both show a 6? (independent events)",
                    ["A) 1/6", "B) 1/12", "C) 1/36", "D) 2/6"],
                    "C", "Since the rolls are independent, P(both 6) = 1/6 x 1/6 = 1/36.",
                    "Multiply the individual probabilities.", "independent events", "advanced", 125,
                ),
                self._question(
                    "A bag has 3 red and 2 blue marbles. What is P(drawing a red marble)?",
                    ["A) 2/5", "B) 3/5", "C) 1/2", "D) 3/2"],
                    "B", "There are 5 total marbles, 3 of which are red, so P(red) = 3/5.",
                    "Count favorable outcomes over total outcomes.", "basic probability", "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": "The Chance Chronicles",
            "topic": "Probability",
            "description": "Explore the Chance Chronicles to master the fundamentals of probability.",
            "world_name": "The Chance Chronicles",
            "story_preview": "The world of Chance has grown unpredictable and chaotic. "
                              "Your mission is to restore order by mastering probability, "
                              "from basic chance to full distributions.",
            "opening_scene": "Dice tumble endlessly through the air, coins spin without "
                              "landing — chance itself feels broken.",
            "ending_scene": "The Distribution Observatory locks into place, every outcome "
                             "now mapped and understood.",
            "learning_objectives": [
                "Calculate basic probability",
                "Understand sample space",
                "Calculate probability of independent events",
                "Understand conditional probability",
                "Understand probability distributions",
            ],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }

    # ------------------------------------------------------------------
    # GENERIC FALLBACK — works for ANY topic not curated above
    # ------------------------------------------------------------------
    def _generic_adventure(self, topic: str, difficulty: str, domain: str) -> Dict[str, Any]:
        top_lower = topic.lower()
        if any(k in top_lower for k in ["cyber", "security", "phish", "email"]):
            bg = "email_mockup"
        elif any(k in top_lower for k in ["python", "code", "loop", "program", "java", "script", "dev", "c++"]):
            bg = "code_editor"
        elif any(k in top_lower for k in ["server", "network", "data", "ml", "machine", "ai", "infra", "cloud"]):
            bg = "server_room"
        else:
            bg = "comic_panel"

        concepts = [
            f"Introduction to {topic}",
            f"Core principles of {topic}",
            f"Key components of {topic}",
            f"Applying {topic} in practice",
            f"Mastering {topic}",
        ]
        chapter_titles = [
            f"The Gates of {topic}",
            f"The {topic} Workshop",
            f"The {topic} Trials",
            f"The {topic} Proving Grounds",
            f"The {topic} Summit",
        ]
        world_events = ["SUN_CRYSTAL_ACTIVATED", "FOREST_RESTORED", "RIVER_FLOWING",
                        "CITY_REPAIRED", "PORTAL_OPENED"]
        chapters = []
        for i in range(5):
            gameplay = GAMEPLAY_CYCLE[i % len(GAMEPLAY_CYCLE)]
            is_last = i == 4
            concept = concepts[i]

            gameplay_config = None
            if i == 0:
                # Chapter 1 HOTSPOT setup
                gameplay = "HOTSPOT"
                gameplay_config = {
                    "id": f"hotspot_{topic.replace(' ', '_').lower()}_1",
                    "title": f"Explore {topic}",
                    "instruction": f"Find the core element of {concepts[0]}.",
                    "background": bg,
                    "hotspots": [
                        {
                            "id": "correct_element",
                            "x": 360,
                            "y": 240,
                            "width": 220,
                            "height": 90,
                            "correct": True,
                            "feedback": f"Correct! You identified the foundational element of {concept}."
                        },
                        {
                            "id": "distractor_element",
                            "x": 140,
                            "y": 240,
                            "width": 160,
                            "height": 90,
                            "correct": False,
                            "feedback": f"Not quite. Look closer at the core principles of {topic}."
                        }
                    ],
                    "xpReward": 75,
                    "successMessage": f"Great job! You mastered the key element of {concept}.",
                    "correctAnswer": "B",
                    "missMessage": f"Focus on the primary building block of {topic}."
                }

            question = self._question(
                f"Which statement best reflects an important idea within '{concept}'?",
                [
                    f"A) {concept} has no relevance to {topic}",
                    f"B) {concept} is a foundational building block for understanding {topic}",
                    f"C) {concept} should be memorized without understanding",
                    f"D) {concept} only applies outside of {topic}",
                ],
                "B",
                f"{concept} builds directly toward a working understanding of {topic}, "
                f"connecting foundational ideas to practical mastery.",
                f"Think about how '{concept}' fits into the bigger picture of {topic}.",
                concept,
                "advanced" if is_last else "beginner",
                150 if is_last else 100,
            )
            ch = self._chapter(
                i + 1, chapter_titles[i],
                f"You arrive at {chapter_titles[i]}, where the mysteries of {concept} "
                f"await. Only by mastering this idea can you continue your journey "
                f"through {topic}.",
                concept,
                f"Understand {concept}.",
                f"Prove your understanding of {concept} to progress.",
                gameplay, world_events[i],
                "advanced" if is_last else "beginner",
                [question],
                150 if is_last else 100,
                gameplay_config=gameplay_config
            )
            if is_last:
                ch["gameplay_type"] = "BOSS_CHALLENGE"
            chapters.append(ch)

        final_challenge = {
            "questions": [
                self._question(
                    f"Overall, why is understanding {topic} valuable?",
                    [f"A) It has no practical value", f"B) It builds a useful, transferable "
                     f"skill set applicable to real-world problems", "C) It should be avoided",
                     "D) It cannot be learned"],
                    "B", f"A solid grasp of {topic} builds transferable skills applicable to "
                    f"real-world situations and further learning.",
                    f"Consider how {topic} connects to broader real-world applications.",
                    concepts[-1], "advanced", 125,
                ),
                self._question(
                    f"Which best summarizes the journey through {topic} you just completed?",
                    ["A) A random sequence of unrelated facts",
                     f"B) A structured progression from foundational to advanced ideas in {topic}",
                     "C) A single isolated fact", "D) An unrelated detour"],
                    "B", f"The adventure walked through a structured progression, from "
                    f"foundational ideas to advanced mastery of {topic}.",
                    "Think about how each chapter built on the last.",
                    concepts[0], "advanced", 125,
                ),
            ],
            "passing_score": 70,
            "bonus_xp": 500,
        }
        return {
            "title": f"The {topic} Odyssey",
            "topic": topic,
            "description": f"An adaptive learning adventure teaching the fundamentals of {topic}.",
            "world_name": f"The {topic} Odyssey",
            "story_preview": f"A realm shaped entirely by the ideas of {topic} has fallen "
                              f"into disarray. Your mission is to restore it by mastering "
                              f"{topic}, one chapter at a time.",
            "opening_scene": f"The gates to the world of {topic} creak open before you, "
                              f"revealing a realm waiting to be understood.",
            "ending_scene": f"You have mastered {topic}. The realm stabilizes, "
                             f"transformed by your understanding.",
            "learning_objectives": [f"Understand {c}" for c in concepts],
            "chapters": chapters,
            "final_challenge": final_challenge,
        }
