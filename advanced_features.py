#!/usr/bin/env python3
"""
Advanced Features for Codebase Reconstruction
Includes token similarity analysis and macro-level story generation
"""

import re
from pathlib import Path
from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict
from dataclasses import dataclass
import json


@dataclass
class FileRelationship:
    """Represents a relationship between two files"""
    file1: str
    file2: str
    similarity_score: float
    shared_tokens: Set[str]
    relationship_type: str  # 'imports', 'similar_content', 'shared_functionality'


@dataclass
class ComponentCluster:
    """Represents a cluster of related files"""
    name: str
    files: List[str]
    purpose: str
    key_functions: List[str]
    dependencies: List[str]


@dataclass
class ArchitecturalChapter:
    """Represents a high-level architectural narrative"""
    title: str
    timeframe: Tuple[int, int]  # (start_commit_idx, end_commit_idx)
    theme: str
    key_commits: List[str]
    components_affected: List[str]
    narrative: str


class TokenSimilarityAnalyzer:
    """Analyzes token-level similarity between files"""
    
    def __init__(self):
        self.file_tokens: Dict[str, Set[str]] = {}
    
    def extract_tokens(self, content: str, filepath: str) -> Set[str]:
        """Extract meaningful tokens from source code"""
        ext = Path(filepath).suffix
        tokens = set()
        
        # Remove comments and strings
        content = self._remove_comments_and_strings(content, ext)
        
        # Extract identifiers (function names, class names, variable names)
        # Match word-like patterns
        identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', content)
        
        # Filter out common keywords
        keywords = self._get_language_keywords(ext)
        tokens = {id for id in identifiers if id not in keywords and len(id) > 2}
        
        return tokens
    
    def _remove_comments_and_strings(self, content: str, ext: str) -> str:
        """Remove comments and string literals"""
        if ext == '.py':
            # Remove Python comments and strings
            content = re.sub(r'#.*$', '', content, flags=re.MULTILINE)
            content = re.sub(r'""".*?"""', '', content, flags=re.DOTALL)
            content = re.sub(r"'''.*?'''", '', content, flags=re.DOTALL)
            content = re.sub(r'"[^"]*"', '', content)
            content = re.sub(r"'[^']*'", '', content)
        
        elif ext in ['.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs']:
            # Remove C-style comments
            content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
            content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
            content = re.sub(r'"[^"]*"', '', content)
            content = re.sub(r"'[^']*'", '', content)
        
        return content
    
    def _get_language_keywords(self, ext: str) -> Set[str]:
        """Get reserved keywords for a language"""
        keywords = {
            '.py': {'def', 'class', 'if', 'else', 'elif', 'for', 'while', 'try', 'except', 
                   'import', 'from', 'return', 'yield', 'with', 'as', 'pass', 'break', 
                   'continue', 'lambda', 'and', 'or', 'not', 'in', 'is', 'None', 'True', 'False'},
            '.js': {'function', 'const', 'let', 'var', 'if', 'else', 'for', 'while', 'return',
                   'class', 'extends', 'import', 'export', 'from', 'async', 'await', 'try', 'catch'},
            '.java': {'public', 'private', 'protected', 'class', 'interface', 'extends', 'implements',
                     'if', 'else', 'for', 'while', 'return', 'new', 'this', 'static', 'final'},
            '.cpp': {'class', 'public', 'private', 'protected', 'virtual', 'if', 'else', 'for',
                    'while', 'return', 'new', 'delete', 'this', 'namespace', 'using'},
        }
        
        return keywords.get(ext, set())
    
    def calculate_similarity(self, file1_content: str, file1_path: str,
                           file2_content: str, file2_path: str) -> float:
        """Calculate similarity between two files using Jaccard similarity"""
        tokens1 = self.extract_tokens(file1_content, file1_path)
        tokens2 = self.extract_tokens(file2_content, file2_path)
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = tokens1 & tokens2
        union = tokens1 | tokens2
        
        return len(intersection) / len(union)
    
    def find_similar_files(self, files_content: Dict[str, str], 
                          threshold: float = 0.3) -> List[FileRelationship]:
        """Find pairs of similar files"""
        relationships = []
        files = list(files_content.keys())
        
        for i in range(len(files)):
            for j in range(i + 1, len(files)):
                file1, file2 = files[i], files[j]
                
                # Calculate similarity
                similarity = self.calculate_similarity(
                    files_content[file1], file1,
                    files_content[file2], file2
                )
                
                if similarity >= threshold:
                    tokens1 = self.extract_tokens(files_content[file1], file1)
                    tokens2 = self.extract_tokens(files_content[file2], file2)
                    shared = tokens1 & tokens2
                    
                    # Determine relationship type
                    rel_type = self._infer_relationship_type(file1, file2, shared)
                    
                    relationships.append(FileRelationship(
                        file1=file1,
                        file2=file2,
                        similarity_score=similarity,
                        shared_tokens=shared,
                        relationship_type=rel_type
                    ))
        
        return relationships
    
    def _infer_relationship_type(self, file1: str, file2: str, 
                                shared_tokens: Set[str]) -> str:
        """Infer the type of relationship between files"""
        # Check for import relationships
        if any(token in shared_tokens for token in ['import', 'require', 'include']):
            return 'imports'
        
        # Check for test relationships
        if 'test' in file1.lower() or 'test' in file2.lower():
            return 'test_coverage'
        
        # Check for similar directory
        if Path(file1).parent == Path(file2).parent:
            return 'sibling_modules'
        
        return 'shared_functionality'


class ComponentDetector:
    """Detects architectural components from file relationships"""
    
    def __init__(self, similarity_analyzer: TokenSimilarityAnalyzer):
        self.analyzer = similarity_analyzer
    
    def detect_components(self, relationships: List[FileRelationship],
                         all_files: List[str]) -> List[ComponentCluster]:
        """Detect component clusters from file relationships"""
        # Build adjacency graph
        graph = defaultdict(set)
        for rel in relationships:
            graph[rel.file1].add(rel.file2)
            graph[rel.file2].add(rel.file1)
        
        # Find connected components using DFS
        visited = set()
        clusters = []
        
        for file in all_files:
            if file not in visited:
                cluster_files = self._dfs(file, graph, visited)
                if len(cluster_files) > 1:  # Only keep clusters with multiple files
                    cluster = self._create_cluster(cluster_files, relationships)
                    clusters.append(cluster)
        
        return clusters
    
    def _dfs(self, start: str, graph: Dict[str, Set[str]], visited: Set[str]) -> List[str]:
        """Depth-first search to find connected component"""
        stack = [start]
        component = []
        
        while stack:
            node = stack.pop()
            if node not in visited:
                visited.add(node)
                component.append(node)
                stack.extend(graph[node] - visited)
        
        return component
    
    def _create_cluster(self, files: List[str], 
                       relationships: List[FileRelationship]) -> ComponentCluster:
        """Create a component cluster from a group of files"""
        # Determine cluster name from common directory
        common_dir = self._find_common_directory(files)
        name = common_dir if common_dir else "Misc Component"
        
        # Infer purpose from file names and relationships
        purpose = self._infer_purpose(files, relationships)
        
        # Extract key functions (placeholder - would need file content)
        key_functions = []
        
        # Find dependencies (files outside cluster that are referenced)
        dependencies = []
        for rel in relationships:
            if rel.file1 in files and rel.file2 not in files:
                dependencies.append(rel.file2)
            elif rel.file2 in files and rel.file1 not in files:
                dependencies.append(rel.file1)
        
        return ComponentCluster(
            name=name,
            files=files,
            purpose=purpose,
            key_functions=key_functions,
            dependencies=list(set(dependencies))
        )
    
    def _find_common_directory(self, files: List[str]) -> str:
        """Find common directory for a group of files"""
        if not files:
            return ""
        
        paths = [Path(f).parts for f in files]
        if not paths:
            return ""
        
        # Find common prefix
        common = []
        for parts in zip(*paths):
            if len(set(parts)) == 1:
                common.append(parts[0])
            else:
                break
        
        return '/'.join(common) if common else ""
    
    def _infer_purpose(self, files: List[str], 
                      relationships: List[FileRelationship]) -> str:
        """Infer the purpose of a component from its files"""
        # Analyze file names
        filenames = [Path(f).stem.lower() for f in files]
        
        # Common patterns
        if any('test' in fn for fn in filenames):
            return "Testing and Quality Assurance"
        elif any('util' in fn or 'helper' in fn for fn in filenames):
            return "Utility Functions and Helpers"
        elif any('model' in fn or 'schema' in fn for fn in filenames):
            return "Data Models and Schemas"
        elif any('view' in fn or 'component' in fn for fn in filenames):
            return "User Interface Components"
        elif any('api' in fn or 'route' in fn or 'endpoint' in fn for fn in filenames):
            return "API Endpoints and Routing"
        elif any('config' in fn or 'setting' in fn for fn in filenames):
            return "Configuration Management"
        elif any('service' in fn for fn in filenames):
            return "Business Logic Services"
        elif any('controller' in fn for fn in filenames):
            return "Request Controllers"
        else:
            return "Core Functionality"


class MacroStoryGenerator:
    """Generates high-level architectural narratives from commit sequences"""
    
    def __init__(self, narratives: List[Dict]):
        self.narratives = narratives
    
    def generate_chapters(self, window_size: int = 10) -> List[ArchitecturalChapter]:
        """Generate architectural chapters from commit sequences"""
        chapters = []
        
        # Group commits into windows
        for i in range(0, len(self.narratives), window_size):
            window = self.narratives[i:i + window_size]
            if len(window) < 3:  # Skip small windows
                continue
            
            chapter = self._analyze_window(window, i, i + len(window) - 1)
            if chapter:
                chapters.append(chapter)
        
        return chapters
    
    def _analyze_window(self, commits: List[Dict], start_idx: int, 
                       end_idx: int) -> Optional[ArchitecturalChapter]:
        """Analyze a window of commits to extract a chapter"""
        # Collect all components affected
        all_components = set()
        all_motivations = []
        commit_hashes = []
        
        for commit in commits:
            all_components.update(commit.get('affected_components', []))
            all_motivations.append(commit['inferred_motivation'])
            commit_hashes.append(commit['commit_hash'])
        
        # Detect theme
        theme = self._detect_theme(all_motivations)
        
        # Generate title
        title = self._generate_title(theme, all_components)
        
        # Generate narrative
        narrative = self._generate_narrative(commits, theme, all_components)
        
        return ArchitecturalChapter(
            title=title,
            timeframe=(start_idx, end_idx),
            theme=theme,
            key_commits=commit_hashes[:5],  # First 5 commits
            components_affected=sorted(list(all_components)),
            narrative=narrative
        )
    
    def _detect_theme(self, motivations: List[str]) -> str:
        """Detect the overarching theme from motivations"""
        motivation_text = ' '.join(motivations).lower()
        
        # Pattern matching for themes
        if motivation_text.count('refactor') >= 3:
            return "Major Refactoring"
        elif motivation_text.count('test') >= 3:
            return "Test Infrastructure Development"
        elif motivation_text.count('fix') >= 3 or motivation_text.count('bug') >= 3:
            return "Stability Improvements"
        elif motivation_text.count('feature') >= 2 or motivation_text.count('add') >= 3:
            return "Feature Development"
        elif 'api' in motivation_text and motivation_text.count('add') >= 2:
            return "API Expansion"
        elif 'security' in motivation_text or 'auth' in motivation_text:
            return "Security Enhancement"
        else:
            return "Incremental Development"
    
    def _generate_title(self, theme: str, components: Set[str]) -> str:
        """Generate a title for the chapter"""
        if not components:
            return f"Chapter: {theme}"
        
        # Take the most prominent component
        main_component = sorted(list(components))[0]
        return f"{theme}: {main_component}"
    
    def _generate_narrative(self, commits: List[Dict], theme: str, 
                           components: Set[str]) -> str:
        """Generate a narrative for the chapter"""
        narrative_parts = []
        
        # Opening
        narrative_parts.append(f"This phase of development focused on {theme.lower()}.")
        
        # Components
        if components:
            comp_list = ', '.join(sorted(list(components))[:3])
            narrative_parts.append(f"The work primarily affected: {comp_list}.")
        
        # Key achievements
        achievements = []
        for commit in commits:
            if commit.get('confidence_score', 0) >= 0.7:
                achievements.append(commit['inferred_motivation'])
        
        if achievements:
            narrative_parts.append("\nKey achievements:")
            for i, achievement in enumerate(achievements[:3], 1):
                narrative_parts.append(f"  {i}. {achievement}")
        
        # Impact
        total_changes = sum(len(c.get('function_changes', [])) for c in commits)
        narrative_parts.append(f"\nThis phase involved {len(commits)} commits and {total_changes} function changes.")
        
        return '\n'.join(narrative_parts)
    
    def export_story_outline(self, chapters: List[ArchitecturalChapter], 
                            output_path: str):
        """Export the story outline to a file"""
        outline = {
            'total_chapters': len(chapters),
            'chapters': []
        }
        
        for i, chapter in enumerate(chapters, 1):
            outline['chapters'].append({
                'chapter_number': i,
                'title': chapter.title,
                'theme': chapter.theme,
                'commits': f"{chapter.timeframe[0]} - {chapter.timeframe[1]}",
                'components': chapter.components_affected,
                'narrative': chapter.narrative,
                'key_commits': chapter.key_commits
            })
        
        with open(output_path, 'w') as f:
            json.dump(outline, f, indent=2)
        
        print(f"Exported story outline to {output_path}")


def main():
    """Example usage of advanced features"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Advanced Codebase Analysis')
    parser.add_argument('narratives_json', help='Path to narratives JSON file')
    parser.add_argument('--generate-chapters', action='store_true',
                       help='Generate macro-level story chapters')
    parser.add_argument('--window-size', type=int, default=10,
                       help='Window size for chapter generation')
    parser.add_argument('--output', default='story_outline.json',
                       help='Output file for story outline')
    
    args = parser.parse_args()
    
    # Load narratives
    with open(args.narratives_json, 'r') as f:
        data = json.load(f)
    
    narratives = data['narratives']
    
    if args.generate_chapters:
        print("Generating macro-level story chapters...")
        generator = MacroStoryGenerator(narratives)
        chapters = generator.generate_chapters(args.window_size)
        
        print(f"\nGenerated {len(chapters)} chapters:")
        for i, chapter in enumerate(chapters, 1):
            print(f"\n{i}. {chapter.title}")
            print(f"   Theme: {chapter.theme}")
            print(f"   Commits: {chapter.timeframe[0]}-{chapter.timeframe[1]}")
            print(f"   Components: {', '.join(chapter.components_affected[:3])}")
        
        generator.export_story_outline(chapters, args.output)


if __name__ == '__main__':
    main()
