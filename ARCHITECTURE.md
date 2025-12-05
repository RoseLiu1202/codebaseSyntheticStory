# System Architecture

## Overview

The Bottom-Up Reconstruction System processes Git repositories to generate narrative explanations of code evolution through a multi-layer architecture.

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                      │
│                                                               │
│  ┌──────────────────┐         ┌─────────────────┐          │
│  │ HTML Visualizer  │◄────────┤  Query Interface│          │
│  │  - Timeline view │         │  - Function hist│          │
│  │  - Search/filter │         │  - File history │          │
│  │  - Interactive UI│         │  - Component view│         │
│  └──────────────────┘         └─────────────────┘          │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              │ JSON
                              │
┌─────────────────────────────────────────────────────────────┐
│                   NARRATIVE GENERATION LAYER                 │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │        SyntheticNarrativeGenerator                    │  │
│  │  ┌─────────────────┐  ┌──────────────────────────┐  │  │
│  │  │ Motivation      │  │  Subgoal Extraction      │  │  │
│  │  │ Inference       │  │  - Pattern matching      │  │  │
│  │  │ - Keyword match │  │  - Change analysis       │  │  │
│  │  │ - Change pattern│  │                          │  │  │
│  │  └─────────────────┘  └──────────────────────────┘  │  │
│  │                                                        │  │
│  │  ┌─────────────────┐  ┌──────────────────────────┐  │  │
│  │  │ Component       │  │  Architecture Impact     │  │  │
│  │  │ Detection       │  │  - Scope assessment      │  │  │
│  │  │ - Dir analysis  │  │  - Change classification │  │  │
│  │  │ - File patterns │  │                          │  │  │
│  │  └─────────────────┘  └──────────────────────────┘  │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐│  │
│  │  │         Conceptual Story Builder               ││  │
│  │  │  - Narrative assembly                          ││  │
│  │  │  - Confidence scoring                          ││  │
│  │  └──────────────────────────────────────────────────┘│  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              │ CommitInfo + FileChange
                              │
┌─────────────────────────────────────────────────────────────┐
│                   EXTRACTION LAYER                           │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         GitRepositoryProcessor                        │  │
│  │  ┌─────────────────┐  ┌──────────────────────────┐  │  │
│  │  │ Commit          │  │  File Change Extraction  │  │  │
│  │  │ Traversal       │  │  - Diff parsing          │  │  │
│  │  │ - Chronological │  │  - Content retrieval     │  │  │
│  │  │ - Metadata      │  │                          │  │  │
│  │  └─────────────────┘  └──────────────────────────┘  │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐│  │
│  │  │         Function Change Detector               ││  │
│  │  │  - Regex-based extraction                      ││  │
│  │  │  - Signature tracking                          ││  │
│  │  │  - Body comparison                             ││  │
│  │  └──────────────────────────────────────────────────┘│  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              │ Git Commands
                              │
┌─────────────────────────────────────────────────────────────┐
│                     DATA SOURCE LAYER                        │
│                                                               │
│                    ┌──────────────┐                          │
│                    │ Git Repository│                          │
│                    │  - .git/      │                          │
│                    │  - commits    │                          │
│                    │  - files      │                          │
│                    └──────────────┘                          │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Data Source Layer
- **Input**: Local Git repository with commit history
- **Responsibility**: Provides raw Git data
- **Technology**: Git CLI

### 2. Extraction Layer

#### GitRepositoryProcessor
- Executes Git commands to extract commit history
- Parses diffs and file changes
- Retrieves file contents at specific commits
- Extracts function definitions using regex patterns

**Key Methods**:
```python
get_commit_list()          # Chronological commit list
get_file_changes()         # Per-commit file changes
extract_function_changes() # Function-level tracking
```

### 3. Narrative Generation Layer

#### SyntheticNarrativeGenerator
Transforms raw commit data into meaningful narratives.

**Pipeline**:
```
Commit Data
    ↓
Motivation Inference (keyword matching, change patterns)
    ↓
Subgoal Extraction (file-level + function-level goals)
    ↓
Component Detection (directory structure, naming patterns)
    ↓
Architecture Impact (scope + change type assessment)
    ↓
Story Assembly (narrative construction)
    ↓
Confidence Scoring
    ↓
SyntheticCommitNarrative
```

**Heuristics**:
- Keyword matching: "fix", "add", "refactor", etc.
- Change pattern analysis: added/modified/deleted files
- Component inference: directory structure + file naming
- Impact scoring: files touched + lines changed

### 4. User Interface Layer

#### HTML Visualizer
Interactive web interface for exploring narratives.

**Features**:
- Timeline view of commits
- Expandable commit details
- Function history modal
- Search and filtering
- Component-based navigation

#### Query Interface
Programmatic access to specific elements.

**Capabilities**:
- Function evolution tracking
- File history retrieval
- Component analysis
- Custom queries

## Data Flow

### Forward Flow (Processing)

```
Git Repo → Extract Commits → Parse Changes → Generate Narratives → Export JSON
```

### Query Flow (Exploration)

```
User Query → Filter Narratives → Aggregate Results → Present Data
```

## Advanced Features Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                 ADVANCED ANALYSIS LAYER                      │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │        TokenSimilarityAnalyzer                        │  │
│  │  - Extract meaningful tokens                          │  │
│  │  - Calculate Jaccard similarity                       │  │
│  │  - Find related files                                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                           ↓                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           ComponentDetector                           │  │
│  │  - Build relationship graph                           │  │
│  │  - Cluster related files (DFS)                        │  │
│  │  - Infer component purposes                           │  │
│  └──────────────────────────────────────────────────────┘  │
│                           ↓                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          MacroStoryGenerator                          │  │
│  │  - Window-based commit grouping                       │  │
│  │  - Theme detection                                    │  │
│  │  - Chapter narrative generation                       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Data Models

### Core Data Structures

```python
CommitInfo
├── hash: str
├── author: str
├── date: str
├── message: str
├── files_changed: List[str]
├── insertions: int
├── deletions: int
└── diff: str

FileChange
├── filepath: str
├── old_content: Optional[str]
├── new_content: Optional[str]
├── change_type: str  # 'added', 'modified', 'deleted'
└── diff: str

FunctionChange
├── function_name: str
├── filepath: str
├── old_signature: Optional[str]
├── new_signature: Optional[str]
├── old_body: Optional[str]
├── new_body: Optional[str]
└── change_type: str

SyntheticCommitNarrative
├── commit_hash: str
├── original_message: str
├── inferred_motivation: str
├── subgoals: List[str]
├── affected_components: List[str]
├── architectural_impact: str
├── function_changes: List[Dict]
├── conceptual_story: str
└── confidence_score: float
```

## Processing Pipeline

### Bottom-Up Reconstruction Flow

```
1. INITIALIZATION
   ├── Validate Git repository
   └── Initialize processors

2. COMMIT TRAVERSAL (oldest → newest)
   ├── Extract commit metadata
   ├── Get file changes
   ├── Extract function changes
   └── Store raw data

3. NARRATIVE GENERATION (per commit)
   ├── Infer motivation from message + changes
   ├── Extract subgoals from diff patterns
   ├── Detect affected components
   ├── Assess architectural impact
   ├── Build conceptual story
   └── Calculate confidence score

4. AGGREGATION
   ├── Collect all narratives
   ├── Build indices (function → commits, file → commits)
   └── Generate summary statistics

5. EXPORT
   ├── Serialize to JSON
   ├── Generate HTML visualization
   └── Create query interfaces
```

## Extensibility Points

### 1. Function Extraction
Add support for new languages in `_extract_functions()`:
```python
if ext == '.your_language':
    pattern = r'your_function_pattern'
    # Custom extraction logic
```

### 2. Motivation Inference
Add domain-specific patterns in `_infer_motivation()`:
```python
if 'your_keyword' in original:
    return "Your Custom Motivation: ..."
```

### 3. Component Detection
Add custom mappings in config:
```json
{
  "component_detection": {
    "custom_mappings": {
      "your_path/": "Your Component"
    }
  }
}
```

### 4. Visualization
Modify HTML templates in `HTMLVisualizationGenerator`:
```python
def _get_css(self):
    # Customize styles
    
def _get_javascript(self):
    # Add new interactive features
```

## Performance Characteristics

### Time Complexity
- Commit traversal: O(n) where n = number of commits
- Function extraction: O(m × f) where m = files changed, f = functions per file
- Narrative generation: O(n)
- Similarity analysis: O(f²) where f = total files

### Space Complexity
- Commit storage: O(n)
- Function index: O(total functions across all commits)
- Narratives: O(n)

### Optimization Strategies
1. Limit commit processing with `--max-commits`
2. Cache file contents
3. Parallel processing (future enhancement)
4. Incremental updates (future enhancement)

## Security Considerations

1. **Git Command Injection**: All Git commands use subprocess with proper escaping
2. **File Path Traversal**: Paths are validated against repository root
3. **Memory Limits**: Large diffs and files are truncated
4. **Untrusted Repos**: System reads but doesn't execute code

## Future Architecture Enhancements

### Planned Features
1. **AST-based Analysis**: Replace regex with proper parsing
2. **LLM Integration**: Enhance narratives with AI
3. **Cross-repo Analysis**: Track dependencies
4. **Real-time Updates**: Watch for new commits
5. **Collaborative Features**: Share and refine narratives
6. **IDE Integration**: VS Code extension

### Scalability Improvements
1. Database backend for large repositories
2. Distributed processing
3. Incremental updates
4. Caching layer
5. API server for remote access
