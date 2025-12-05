# Bottom-Up Codebase Reconstruction System

A system for understanding unfamiliar codebases through synthetic commit histories and narrative explanations.

## Overview

This project generates "stories" from Git repositories by:
1. **Processing commits chronologically** (bottom-up)
2. **Extracting function-level changes** from diffs
3. **Generating synthetic narratives** that explain motivations, subgoals, and architectural impact
4. **Creating interactive visualizations** for exploration

## Key Features

### Two-Way Navigation
- **Micro-level**: Trace specific functions, files, and code changes
- **Macro-level**: Understand architectural decisions and component evolution

### Synthetic Narratives
Each commit gets:
- **Inferred motivation**: Why the change was made
- **Subgoals**: What steps were taken
- **Component impact**: Which parts of the system were affected
- **Architectural impact**: How it changed the codebase structure
- **Confidence score**: How reliable the inference is

### Interactive Visualization
- Clickable commit timeline
- Function history tracking
- Component filtering
- Search across all narratives
- Expandable detail views

## Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd codebase-reconstruction

# Install Python dependencies (Python 3.8+)
pip install --break-system-packages -r requirements.txt

# Or create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Quick Start

### 1. Process a Repository

```bash
# Basic usage - process entire repository
python bottom_up_reconstruction.py /path/to/your/repo

# Limit to recent commits
python bottom_up_reconstruction.py /path/to/your/repo --max-commits 50

# Specify output file
python bottom_up_reconstruction.py /path/to/your/repo --output my_analysis.json
```

### 2. Generate Interactive Visualization

```bash
# Create HTML visualization
python html_visualization.py narratives.json --output explorer.html

# Open in browser
open explorer.html  # On macOS
xdg-open explorer.html  # On Linux
start explorer.html  # On Windows
```

### 3. Query Specific Elements

```bash
# Get history of a specific function
python bottom_up_reconstruction.py /path/to/repo --function "process_data"

# Get history of a specific file
python bottom_up_reconstruction.py /path/to/repo --file "src/utils.py"

# Combine both
python bottom_up_reconstruction.py /path/to/repo --function "process_data" --file "src/utils.py"
```

## System Architecture

```
bottom_up_reconstruction.py
├── GitRepositoryProcessor      # Extracts Git history
├── SyntheticNarrativeGenerator # Creates narratives
└── BottomUpReconstructor       # Orchestrates the process

html_visualization.py
└── HTMLVisualizationGenerator  # Creates interactive UI
```

## How It Works

### 1. Commit Processing
```
For each commit (oldest → newest):
  ├── Extract metadata (author, date, message)
  ├── Identify changed files
  ├── Extract function-level changes
  └── Calculate statistics
```

### 2. Narrative Generation
```
For each commit:
  ├── Infer motivation from message + changes
  ├── Extract subgoals from diff patterns
  ├── Identify affected components
  ├── Assess architectural impact
  ├── Create conceptual story
  └── Calculate confidence score
```

### 3. Function Tracking
```
For each function:
  ├── Detect when added/modified/deleted
  ├── Track signature changes
  ├── Build evolution timeline
  └── Link to commit narratives
```

## Output Format

### narratives.json
```json
{
  "repository": "/path/to/repo",
  "generated_at": "2024-12-05T10:30:00",
  "total_commits": 150,
  "narratives": [
    {
      "commit_hash": "abc123...",
      "original_message": "Add user authentication",
      "inferred_motivation": "New Feature: Introduced authentication.py to add new functionality",
      "subgoals": [
        "Create authentication.py to introduce new functionality",
        "Implement 3 new function(s): login, logout, verify_token"
      ],
      "affected_components": ["API Layer", "Security"],
      "architectural_impact": "Moderate impact: Additive - expands system capabilities. Touched 3 file(s) and 5 function(s).",
      "function_changes": [
        {
          "function_name": "login",
          "filepath": "src/auth.py",
          "change_type": "added",
          "new_signature": "def login(username: str, password: str) -> Token:"
        }
      ],
      "conceptual_story": "This commit represents: New Feature...",
      "confidence_score": 0.75
    }
  ]
}
```

## Use Cases

### 1. Quick Onboarding
Understand a new codebase's evolution without reading every file:
```bash
python bottom_up_reconstruction.py /path/to/unfamiliar/repo
python html_visualization.py narratives.json
# Open explorer.html and navigate the story
```

### 2. Debugging
Trace how a buggy function evolved:
```bash
python bottom_up_reconstruction.py /path/to/repo --function "calculate_total"
```

### 3. Refactoring Planning
Understand component relationships and dependencies:
```bash
python bottom_up_reconstruction.py /path/to/repo --max-commits 100
# Check "Affected Components" in the HTML view
```

### 4. Code Review
Generate context for understanding large PRs:
```bash
# Process just the feature branch commits
git log main..feature-branch --format=%H > commits.txt
# Use the commit list to analyze specific changes
```

## Advanced Usage

### Custom Function Extraction
Extend `_extract_functions()` in `bottom_up_reconstruction.py` to support more languages:

```python
def _extract_functions(self, content: Optional[str], filepath: str) -> List[Tuple[str, str, str]]:
    """Add support for Go, Rust, etc."""
    ext = Path(filepath).suffix
    
    if ext == '.go':
        # Add Go function pattern
        pattern = r'func\s+(\w+)\s*\([^)]*\)'
        # ... implement extraction
    
    elif ext == '.rs':
        # Add Rust function pattern
        pattern = r'fn\s+(\w+)\s*\([^)]*\)'
        # ... implement extraction
```

### Custom Narrative Heuristics
Modify `_infer_motivation()` to detect domain-specific patterns:

```python
def _infer_motivation(self, commit: CommitInfo, ...) -> str:
    original = commit.message.lower()
    
    # Add custom patterns for your domain
    if 'migration' in original:
        return "Database Migration: Schema changes for..."
    
    if 'security' in original or 'cve' in original:
        return "Security Patch: Addressing vulnerability in..."
```

## Extending the System

### Add Token Similarity Analysis
Future enhancement: Compare files using embeddings to infer relationships:

```python
from sentence_transformers import SentenceTransformer

class TokenSimilarityAnalyzer:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def compare_files(self, file1_content, file2_content):
        embeddings = self.model.encode([file1_content, file2_content])
        similarity = cosine_similarity(embeddings[0], embeddings[1])
        return similarity
```

### Add Macro-Level Story Generation
Build higher-level narratives from commit sequences:

```python
class MacroStoryGenerator:
    def generate_chapter(self, commits: List[CommitInfo]) -> str:
        """Group related commits into architectural chapters"""
        # Cluster by components affected
        # Identify refactoring sequences
        # Detect feature development arcs
```

## Configuration

Create a `config.json` file:

```json
{
  "max_confidence_threshold": 0.8,
  "min_function_lines": 3,
  "narrative_compression": "medium",
  "component_detection": {
    "use_folder_structure": true,
    "custom_mappings": {
      "api/": "API Layer",
      "models/": "Data Models",
      "views/": "User Interface"
    }
  }
}
```

## Limitations and Future Work

### Current Limitations
- **Function extraction**: Basic regex matching (no full AST parsing)
- **Single repository**: Doesn't track cross-repo dependencies
- **No semantic analysis**: Can't understand code intent deeply
- **Language support**: Limited to common patterns in Python, JS, Java, C++

### Research Questions
1. How accurate do synthetic narratives need to be?
2. When does "plausible but fictional" become misleading?
3. How much narrative compression is acceptable?

### Future Enhancements
- [ ] AST-based function tracking
- [ ] Token-level similarity with embeddings
- [ ] Macro-level story generation
- [ ] Multi-repository support
- [ ] Integration with IDE extensions
- [ ] Real-time commit analysis
- [ ] LLM-powered narrative enhancement
- [ ] Interactive narrative refinement

## Contributing

This is a research project exploring narrative-based code understanding. Contributions welcome:

1. **Better function extraction**: Add AST parsing for more languages
2. **Smarter narratives**: Improve heuristics for motivation inference
3. **UI enhancements**: Add timeline view, dependency graphs
4. **Performance**: Optimize for large repositories (10K+ commits)

## License

MIT License - see LICENSE file

## Citation

If you use this in research:
```
@software{codebase_reconstruction,
  title={Story-Oriented Codebase Understanding Through Synthetic Histories},
  author={[Your Name]},
  year={2024},
  url={https://github.com/yourusername/codebase-reconstruction}
}
```

## Contact

For questions or collaboration: [your-email]

---

**Remember**: The narratives are synthetic and plausible, not guaranteed to be factually accurate. Use them as a helpful lens, not absolute truth.
