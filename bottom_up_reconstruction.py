#!/usr/bin/env python3
"""
Bottom-Up Reconstruction System
Processes Git repositories to generate synthetic commit histories and narratives.
"""

import os
import subprocess
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib


@dataclass
class CommitInfo:
    """Represents a single commit"""
    hash: str
    author: str
    date: str
    message: str
    files_changed: List[str]
    insertions: int
    deletions: int
    diff: str
    

@dataclass
class FileChange:
    """Represents changes to a single file"""
    filepath: str
    old_content: Optional[str]
    new_content: Optional[str]
    change_type: str  # 'added', 'modified', 'deleted'
    diff: str


@dataclass
class FunctionChange:
    """Represents changes to a specific function"""
    function_name: str
    filepath: str
    old_signature: Optional[str]
    new_signature: Optional[str]
    old_body: Optional[str]
    new_body: Optional[str]
    change_type: str


@dataclass
class SyntheticCommitNarrative:
    """Synthetic narrative for a commit"""
    commit_hash: str
    original_message: str
    inferred_motivation: str
    subgoals: List[str]
    affected_components: List[str]
    architectural_impact: str
    function_changes: List[Dict]
    conceptual_story: str
    confidence_score: float  # 0-1, how confident we are in this narrative


class GitRepositoryProcessor:
    """Processes a Git repository to extract commit history"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()
        if not self._is_git_repo():
            raise ValueError(f"{repo_path} is not a Git repository")
    
    def _is_git_repo(self) -> bool:
        """Check if directory is a Git repository"""
        return (self.repo_path / ".git").exists()
    
    def _run_git_command(self, command: List[str]) -> str:
        """Execute a Git command and return output"""
        try:
            result = subprocess.run(
                ["git"] + command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            print(f"Git command failed: {e}")
            return ""
    
    def get_commit_list(self, max_commits: Optional[int] = None) -> List[CommitInfo]:
        """Get list of all commits in chronological order (oldest first)"""
        # Get commit hashes in reverse order (oldest first)
        cmd = ["log", "--reverse", "--format=%H"]
        if max_commits:
            cmd.append(f"-n{max_commits}")
        
        commit_hashes = self._run_git_command(cmd).strip().split('\n')
        commits = []
        
        for hash in commit_hashes:
            if not hash:
                continue
            commit = self._get_commit_info(hash)
            if commit:
                commits.append(commit)
        
        return commits
    
    def _get_commit_info(self, commit_hash: str) -> Optional[CommitInfo]:
        """Get detailed information about a specific commit"""
        # Get commit metadata
        format_str = "%an%n%ai%n%s%n%b"
        info = self._run_git_command(["show", "-s", f"--format={format_str}", commit_hash])
        
        if not info:
            return None
        
        lines = info.split('\n')
        author = lines[0] if len(lines) > 0 else "Unknown"
        date = lines[1] if len(lines) > 1 else ""
        subject = lines[2] if len(lines) > 2 else ""
        body = '\n'.join(lines[3:]).strip() if len(lines) > 3 else ""
        message = f"{subject}\n{body}".strip()
        
        # Get files changed
        files_output = self._run_git_command(["diff-tree", "--no-commit-id", "--name-only", "-r", commit_hash])
        files_changed = [f.strip() for f in files_output.split('\n') if f.strip()]
        
        # Get stats
        stats = self._run_git_command(["show", "--stat", "--format=", commit_hash])
        insertions, deletions = self._parse_stats(stats)
        
        # Get full diff
        diff = self._run_git_command(["show", commit_hash])
        
        return CommitInfo(
            hash=commit_hash,
            author=author,
            date=date,
            message=message,
            files_changed=files_changed,
            insertions=insertions,
            deletions=deletions,
            diff=diff
        )
    
    def _parse_stats(self, stats: str) -> Tuple[int, int]:
        """Parse insertion/deletion stats from git output"""
        insertions = 0
        deletions = 0
        
        # Look for pattern like "3 insertions(+), 2 deletions(-)"
        match = re.search(r'(\d+) insertion', stats)
        if match:
            insertions = int(match.group(1))
        
        match = re.search(r'(\d+) deletion', stats)
        if match:
            deletions = int(match.group(1))
        
        return insertions, deletions
    
    def get_file_changes(self, commit_hash: str) -> List[FileChange]:
        """Extract detailed file changes from a commit"""
        changes = []
        
        # Get list of changed files with their status
        files_output = self._run_git_command([
            "diff-tree", "--no-commit-id", "--name-status", "-r", commit_hash
        ])
        
        for line in files_output.strip().split('\n'):
            if not line:
                continue
            
            parts = line.split('\t', 1)
            if len(parts) != 2:
                continue
            
            status = parts[0]
            filepath = parts[1]
            
            # Determine change type
            if status == 'A':
                change_type = 'added'
            elif status == 'D':
                change_type = 'deleted'
            elif status.startswith('M'):
                change_type = 'modified'
            else:
                change_type = 'modified'
            
            # Get file contents before and after
            old_content = self._get_file_at_commit(filepath, f"{commit_hash}^") if change_type != 'added' else None
            new_content = self._get_file_at_commit(filepath, commit_hash) if change_type != 'deleted' else None
            
            # Get diff for this file
            diff = self._run_git_command(["show", commit_hash, "--", filepath])
            
            changes.append(FileChange(
                filepath=filepath,
                old_content=old_content,
                new_content=new_content,
                change_type=change_type,
                diff=diff
            ))
        
        return changes
    
    def _get_file_at_commit(self, filepath: str, commit: str) -> Optional[str]:
        """Get file content at a specific commit"""
        try:
            content = self._run_git_command(["show", f"{commit}:{filepath}"])
            return content
        except:
            return None
    
    def extract_function_changes(self, file_change: FileChange) -> List[FunctionChange]:
        """Extract function-level changes from a file change"""
        # This is a simplified version - you'd want more sophisticated AST parsing
        function_changes = []
        
        if file_change.change_type == 'added':
            # Extract all functions from new file
            functions = self._extract_functions(file_change.new_content, file_change.filepath)
            for func_name, signature, body in functions:
                function_changes.append(FunctionChange(
                    function_name=func_name,
                    filepath=file_change.filepath,
                    old_signature=None,
                    new_signature=signature,
                    old_body=None,
                    new_body=body,
                    change_type='added'
                ))
        
        elif file_change.change_type == 'deleted':
            # Extract all functions from old file
            functions = self._extract_functions(file_change.old_content, file_change.filepath)
            for func_name, signature, body in functions:
                function_changes.append(FunctionChange(
                    function_name=func_name,
                    filepath=file_change.filepath,
                    old_signature=signature,
                    new_signature=None,
                    old_body=body,
                    new_body=None,
                    change_type='deleted'
                ))
        
        elif file_change.change_type == 'modified':
            # Compare functions in old and new versions
            old_functions = {name: (sig, body) for name, sig, body in 
                           self._extract_functions(file_change.old_content, file_change.filepath)}
            new_functions = {name: (sig, body) for name, sig, body in 
                           self._extract_functions(file_change.new_content, file_change.filepath)}
            
            all_names = set(old_functions.keys()) | set(new_functions.keys())
            
            for name in all_names:
                old_sig, old_body = old_functions.get(name, (None, None))
                new_sig, new_body = new_functions.get(name, (None, None))
                
                if old_sig is None:
                    change_type = 'added'
                elif new_sig is None:
                    change_type = 'deleted'
                else:
                    change_type = 'modified'
                
                function_changes.append(FunctionChange(
                    function_name=name,
                    filepath=file_change.filepath,
                    old_signature=old_sig,
                    new_signature=new_sig,
                    old_body=old_body,
                    new_body=new_body,
                    change_type=change_type
                ))
        
        return function_changes
    
    def _extract_functions(self, content: Optional[str], filepath: str) -> List[Tuple[str, str, str]]:
        """Extract function definitions from source code"""
        if not content:
            return []
        
        functions = []
        ext = Path(filepath).suffix
        
        # Python functions
        if ext == '.py':
            pattern = r'^\s*(def|async def)\s+(\w+)\s*\([^)]*\)(?:\s*->\s*[^:]+)?:'
            for match in re.finditer(pattern, content, re.MULTILINE):
                func_name = match.group(2)
                signature = match.group(0).strip()
                # Extract body (simplified - just get next few lines)
                start_pos = match.end()
                lines = content[start_pos:].split('\n')
                body_lines = []
                for line in lines[:20]:  # Get up to 20 lines
                    if line and not line[0].isspace() and line.strip():
                        break
                    body_lines.append(line)
                body = '\n'.join(body_lines)
                functions.append((func_name, signature, body))
        
        # JavaScript/TypeScript functions
        elif ext in ['.js', '.ts', '.jsx', '.tsx']:
            pattern = r'(?:function\s+(\w+)|const\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|(\w+)\s*\([^)]*\)\s*{)'
            for match in re.finditer(pattern, content):
                func_name = match.group(1) or match.group(2) or match.group(3)
                if func_name:
                    signature = match.group(0).strip()
                    functions.append((func_name, signature, ""))
        
        # Java/C++/C# methods
        elif ext in ['.java', '.cpp', '.cc', '.h', '.cs']:
            pattern = r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\([^)]*\)'
            for match in re.finditer(pattern, content):
                func_name = match.group(1)
                signature = match.group(0).strip()
                functions.append((func_name, signature, ""))
        
        return functions


class SyntheticNarrativeGenerator:
    """Generates synthetic narratives for commits"""
    
    def __init__(self, repo_processor: GitRepositoryProcessor):
        self.repo_processor = repo_processor
    
    def generate_commit_narrative(self, commit: CommitInfo) -> SyntheticCommitNarrative:
        """Generate a synthetic narrative for a single commit"""
        
        # Extract file changes
        file_changes = self.repo_processor.get_file_changes(commit.hash)
        
        # Extract function changes
        all_function_changes = []
        for fc in file_changes:
            func_changes = self.repo_processor.extract_function_changes(fc)
            all_function_changes.extend(func_changes)
        
        # Infer motivation from commit message and changes
        motivation = self._infer_motivation(commit, file_changes, all_function_changes)
        
        # Extract subgoals
        subgoals = self._extract_subgoals(commit, file_changes, all_function_changes)
        
        # Identify affected components
        components = self._identify_components(file_changes)
        
        # Assess architectural impact
        arch_impact = self._assess_architectural_impact(commit, file_changes, all_function_changes)
        
        # Create conceptual story
        story = self._create_conceptual_story(commit, motivation, subgoals, components, arch_impact)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(commit, file_changes, all_function_changes)
        
        # Convert function changes to dicts
        func_changes_dicts = [
            {
                'function_name': fc.function_name,
                'filepath': fc.filepath,
                'change_type': fc.change_type,
                'old_signature': fc.old_signature,
                'new_signature': fc.new_signature
            }
            for fc in all_function_changes
        ]
        
        return SyntheticCommitNarrative(
            commit_hash=commit.hash,
            original_message=commit.message,
            inferred_motivation=motivation,
            subgoals=subgoals,
            affected_components=components,
            architectural_impact=arch_impact,
            function_changes=func_changes_dicts,
            conceptual_story=story,
            confidence_score=confidence
        )
    
    def _infer_motivation(self, commit: CommitInfo, file_changes: List[FileChange], 
                         function_changes: List[FunctionChange]) -> str:
        """Infer the motivation behind a commit"""
        
        # Start with original message
        original = commit.message.lower()
        
        # Look for common patterns
        if any(word in original for word in ['fix', 'bug', 'issue', 'error']):
            return f"Bug Fix: {commit.message.split()[0:10]} - Addressed issues in {len(file_changes)} file(s)"
        
        elif any(word in original for word in ['add', 'new', 'implement', 'create']):
            if len(file_changes) == 1 and file_changes[0].change_type == 'added':
                return f"New Feature: Introduced {Path(file_changes[0].filepath).name} to add new functionality"
            else:
                return f"Feature Addition: Extended system capabilities across {len(file_changes)} file(s)"
        
        elif any(word in original for word in ['refactor', 'restructure', 'reorganize']):
            return f"Refactoring: Improved code structure and organization in {len(file_changes)} file(s)"
        
        elif any(word in original for word in ['test', 'spec']):
            return f"Testing: Added or updated tests covering {len(function_changes)} function(s)"
        
        elif any(word in original for word in ['doc', 'comment', 'readme']):
            return f"Documentation: Updated documentation for better code understanding"
        
        elif any(word in original for word in ['update', 'upgrade', 'modify']):
            return f"Update: Modified existing functionality in {len(file_changes)} file(s)"
        
        else:
            # Generic inference based on changes
            if len(file_changes) == 1 and file_changes[0].change_type == 'added':
                return f"Added new file: {Path(file_changes[0].filepath).name}"
            elif all(fc.change_type == 'modified' for fc in file_changes):
                return f"Modified {len(file_changes)} existing file(s) - likely incremental improvement"
            else:
                return f"Mixed changes affecting {len(file_changes)} file(s)"
    
    def _extract_subgoals(self, commit: CommitInfo, file_changes: List[FileChange],
                         function_changes: List[FunctionChange]) -> List[str]:
        """Extract subgoals from the changes"""
        subgoals = []
        
        # File-level subgoals
        for fc in file_changes:
            filename = Path(fc.filepath).name
            if fc.change_type == 'added':
                subgoals.append(f"Create {filename} to introduce new functionality")
            elif fc.change_type == 'deleted':
                subgoals.append(f"Remove obsolete {filename}")
            elif fc.change_type == 'modified':
                subgoals.append(f"Update {filename} implementation")
        
        # Function-level subgoals
        added_funcs = [fc for fc in function_changes if fc.change_type == 'added']
        if added_funcs:
            subgoals.append(f"Implement {len(added_funcs)} new function(s): {', '.join(f.function_name for f in added_funcs[:3])}")
        
        modified_funcs = [fc for fc in function_changes if fc.change_type == 'modified']
        if modified_funcs:
            subgoals.append(f"Modify {len(modified_funcs)} existing function(s) for improved behavior")
        
        deleted_funcs = [fc for fc in function_changes if fc.change_type == 'deleted']
        if deleted_funcs:
            subgoals.append(f"Remove {len(deleted_funcs)} deprecated function(s)")
        
        return subgoals[:5]  # Limit to top 5 subgoals
    
    def _identify_components(self, file_changes: List[FileChange]) -> List[str]:
        """Identify which architectural components are affected"""
        components = set()
        
        for fc in file_changes:
            path_parts = Path(fc.filepath).parts
            
            # Identify by directory
            if len(path_parts) > 1:
                component = path_parts[0]
                if component not in ['.', '..']:
                    components.add(component)
            
            # Identify by file patterns
            filename = Path(fc.filepath).name.lower()
            if 'test' in filename:
                components.add('Testing')
            elif 'util' in filename or 'helper' in filename:
                components.add('Utilities')
            elif 'config' in filename:
                components.add('Configuration')
            elif 'model' in filename or 'schema' in filename:
                components.add('Data Models')
            elif 'view' in filename or 'ui' in filename or 'component' in filename:
                components.add('User Interface')
            elif 'controller' in filename or 'handler' in filename:
                components.add('Business Logic')
            elif 'api' in filename or 'route' in filename:
                components.add('API Layer')
        
        return sorted(list(components))
    
    def _assess_architectural_impact(self, commit: CommitInfo, file_changes: List[FileChange],
                                    function_changes: List[FunctionChange]) -> str:
        """Assess the architectural impact of the commit"""
        
        # Calculate impact metrics
        num_files = len(file_changes)
        num_funcs = len(function_changes)
        total_lines = commit.insertions + commit.deletions
        
        # Assess scope
        if num_files == 1 and total_lines < 50:
            scope = "Localized"
        elif num_files <= 3 and total_lines < 200:
            scope = "Moderate"
        else:
            scope = "Widespread"
        
        # Assess type of change
        added_files = [fc for fc in file_changes if fc.change_type == 'added']
        deleted_files = [fc for fc in file_changes if fc.change_type == 'deleted']
        
        if added_files and not deleted_files:
            change_type = "Additive - expands system capabilities"
        elif deleted_files and not added_files:
            change_type = "Reductive - simplifies system structure"
        elif added_files and deleted_files:
            change_type = "Transformative - restructures existing components"
        else:
            change_type = "Evolutionary - refines existing implementations"
        
        return f"{scope} impact: {change_type}. Touched {num_files} file(s) and {num_funcs} function(s)."
    
    def _create_conceptual_story(self, commit: CommitInfo, motivation: str, 
                                subgoals: List[str], components: List[str], 
                                arch_impact: str) -> str:
        """Create a narrative story for the commit"""
        
        story_parts = []
        
        # Opening
        story_parts.append(f"This commit represents: {motivation}")
        
        # Components affected
        if components:
            story_parts.append(f"\nIt touches the following architectural components: {', '.join(components)}")
        
        # Subgoals
        if subgoals:
            story_parts.append("\nTo accomplish this, the developer:")
            for i, subgoal in enumerate(subgoals, 1):
                story_parts.append(f"  {i}. {subgoal}")
        
        # Impact
        story_parts.append(f"\nArchitectural impact: {arch_impact}")
        
        # Context from commit message
        if commit.message and len(commit.message) > 20:
            story_parts.append(f"\nOriginal context: {commit.message[:200]}")
        
        return '\n'.join(story_parts)
    
    def _calculate_confidence(self, commit: CommitInfo, file_changes: List[FileChange],
                             function_changes: List[FunctionChange]) -> float:
        """Calculate confidence score for the narrative"""
        
        confidence = 0.5  # Base confidence
        
        # Higher confidence if commit message is descriptive
        if len(commit.message) > 50:
            confidence += 0.1
        if any(word in commit.message.lower() for word in ['because', 'to', 'for']):
            confidence += 0.1
        
        # Lower confidence for large, complex commits
        if len(file_changes) > 10:
            confidence -= 0.1
        if commit.insertions + commit.deletions > 500:
            confidence -= 0.1
        
        # Higher confidence if changes are focused
        if len(self._identify_components(file_changes)) <= 2:
            confidence += 0.1
        
        # Higher confidence if we can extract functions
        if function_changes:
            confidence += 0.1
        
        return max(0.0, min(1.0, confidence))


class BottomUpReconstructor:
    """Main class for bottom-up reconstruction"""
    
    def __init__(self, repo_path: str):
        self.repo_processor = GitRepositoryProcessor(repo_path)
        self.narrative_generator = SyntheticNarrativeGenerator(self.repo_processor)
        self.narratives: List[SyntheticCommitNarrative] = []
    
    def process_repository(self, max_commits: Optional[int] = None) -> List[SyntheticCommitNarrative]:
        """Process entire repository and generate narratives"""
        print(f"Processing repository: {self.repo_processor.repo_path}")
        
        # Get all commits in chronological order
        commits = self.repo_processor.get_commit_list(max_commits)
        print(f"Found {len(commits)} commits")
        
        # Generate narrative for each commit
        self.narratives = []
        for i, commit in enumerate(commits, 1):
            print(f"Processing commit {i}/{len(commits)}: {commit.hash[:8]}")
            narrative = self.narrative_generator.generate_commit_narrative(commit)
            self.narratives.append(narrative)
        
        return self.narratives
    
    def export_narratives(self, output_path: str):
        """Export narratives to JSON file"""
        output = {
            'repository': str(self.repo_processor.repo_path),
            'generated_at': datetime.now().isoformat(),
            'total_commits': len(self.narratives),
            'narratives': [asdict(n) for n in self.narratives]
        }
        
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"Exported narratives to {output_path}")
    
    def get_function_history(self, function_name: str, filepath: Optional[str] = None) -> List[Dict]:
        """Get the evolution history of a specific function"""
        history = []
        
        for narrative in self.narratives:
            for func_change in narrative.function_changes:
                if func_change['function_name'] == function_name:
                    if filepath is None or func_change['filepath'] == filepath:
                        history.append({
                            'commit_hash': narrative.commit_hash,
                            'date': narrative.commit_hash,  # Would need to store date
                            'change_type': func_change['change_type'],
                            'filepath': func_change['filepath'],
                            'motivation': narrative.inferred_motivation,
                            'story': narrative.conceptual_story
                        })
        
        return history
    
    def get_file_history(self, filepath: str) -> List[Dict]:
        """Get the evolution history of a specific file"""
        history = []
        
        for narrative in self.narratives:
            file_changes = [fc for fc in narrative.function_changes if fc['filepath'] == filepath]
            if file_changes:
                history.append({
                    'commit_hash': narrative.commit_hash,
                    'motivation': narrative.inferred_motivation,
                    'changes': file_changes,
                    'story': narrative.conceptual_story,
                    'confidence': narrative.confidence_score
                })
        
        return history
    
    def generate_summary_report(self) -> str:
        """Generate a summary report of the reconstruction"""
        report = []
        report.append("=" * 80)
        report.append("BOTTOM-UP RECONSTRUCTION SUMMARY")
        report.append("=" * 80)
        report.append(f"Repository: {self.repo_processor.repo_path}")
        report.append(f"Total commits analyzed: {len(self.narratives)}")
        report.append("")
        
        # Aggregate statistics
        total_files = set()
        total_functions = set()
        avg_confidence = 0
        
        for narrative in self.narratives:
            for fc in narrative.function_changes:
                total_files.add(fc['filepath'])
                total_functions.add(fc['function_name'])
            avg_confidence += narrative.confidence_score
        
        if self.narratives:
            avg_confidence /= len(self.narratives)
        
        report.append(f"Unique files tracked: {len(total_files)}")
        report.append(f"Unique functions tracked: {len(total_functions)}")
        report.append(f"Average narrative confidence: {avg_confidence:.2f}")
        report.append("")
        
        # Recent commits
        report.append("RECENT COMMITS:")
        report.append("-" * 80)
        for narrative in self.narratives[-5:]:
            report.append(f"\nCommit: {narrative.commit_hash[:8]}")
            report.append(f"Motivation: {narrative.inferred_motivation}")
            report.append(f"Components: {', '.join(narrative.affected_components)}")
            report.append(f"Confidence: {narrative.confidence_score:.2f}")
        
        return '\n'.join(report)


def main():
    """Main entry point for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Bottom-Up Codebase Reconstruction')
    parser.add_argument('repo_path', help='Path to Git repository')
    parser.add_argument('--max-commits', type=int, help='Maximum number of commits to process')
    parser.add_argument('--output', default='narratives.json', help='Output JSON file')
    parser.add_argument('--function', help='Get history for specific function')
    parser.add_argument('--file', help='Get history for specific file')
    
    args = parser.parse_args()
    
    # Create reconstructor
    reconstructor = BottomUpReconstructor(args.repo_path)
    
    # Process repository
    reconstructor.process_repository(args.max_commits)
    
    # Export results
    reconstructor.export_narratives(args.output)
    
    # Print summary
    print("\n" + reconstructor.generate_summary_report())
    
    # Handle specific queries
    if args.function:
        history = reconstructor.get_function_history(args.function, args.file)
        print(f"\n\nHistory for function '{args.function}':")
        print(json.dumps(history, indent=2))
    
    elif args.file:
        history = reconstructor.get_file_history(args.file)
        print(f"\n\nHistory for file '{args.file}':")
        print(json.dumps(history, indent=2))


if __name__ == '__main__':
    main()
