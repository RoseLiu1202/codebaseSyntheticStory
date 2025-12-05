#!/usr/bin/env python3
"""
HTML Visualization Generator for Synthetic Commit Histories
Creates an interactive web interface for exploring codebase narratives
"""

import json
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class HTMLVisualizationGenerator:
    """Generates interactive HTML visualization of synthetic histories"""
    
    def __init__(self, narratives_json_path: str):
        with open(narratives_json_path, 'r') as f:
            self.data = json.load(f)
        self.narratives = self.data['narratives']
    
    def generate_html(self, output_path: str):
        """Generate complete HTML visualization"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Codebase Story Explorer</title>
    <style>
        {self._get_css()}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📖 Codebase Story Explorer</h1>
            <div class="repo-info">
                <strong>Repository:</strong> {self.data['repository']}<br>
                <strong>Generated:</strong> {self.data['generated_at']}<br>
                <strong>Commits:</strong> {self.data['total_commits']}
            </div>
        </header>
        
        <div class="controls">
            <input type="text" id="searchBox" placeholder="Search commits, functions, files...">
            <select id="filterType">
                <option value="all">All Changes</option>
                <option value="feature">New Features</option>
                <option value="bugfix">Bug Fixes</option>
                <option value="refactor">Refactoring</option>
                <option value="test">Tests</option>
            </select>
            <button id="toggleView">Switch to Timeline View</button>
        </div>
        
        <div class="main-content">
            <div class="sidebar">
                <h2>Navigation</h2>
                <div id="commitList" class="commit-list">
                    {self._generate_commit_list()}
                </div>
            </div>
            
            <div class="content-area">
                <div id="commitDetail" class="commit-detail">
                    <p class="placeholder">Select a commit to view its story...</p>
                </div>
            </div>
        </div>
        
        <div id="functionModal" class="modal">
            <div class="modal-content">
                <span class="close">&times;</span>
                <div id="functionHistory"></div>
            </div>
        </div>
    </div>
    
    <script>
        {self._get_javascript()}
    </script>
</body>
</html>"""
        
        with open(output_path, 'w') as f:
            f.write(html)
        
        print(f"Generated HTML visualization: {output_path}")
    
    def _get_css(self) -> str:
        """Get CSS styles"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-bottom: 4px solid #5568d3;
        }
        
        header h1 {
            font-size: 2.5em;
            margin-bottom: 15px;
        }
        
        .repo-info {
            background: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 8px;
            backdrop-filter: blur(10px);
        }
        
        .controls {
            padding: 20px 30px;
            background: #f8f9fa;
            display: flex;
            gap: 15px;
            border-bottom: 1px solid #dee2e6;
        }
        
        #searchBox {
            flex: 1;
            padding: 12px 20px;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 14px;
            transition: all 0.3s;
        }
        
        #searchBox:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        select, button {
            padding: 12px 20px;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            background: white;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            font-weight: 600;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
        }
        
        .main-content {
            display: flex;
            height: calc(100vh - 300px);
        }
        
        .sidebar {
            width: 350px;
            background: #f8f9fa;
            border-right: 1px solid #dee2e6;
            overflow-y: auto;
            padding: 20px;
        }
        
        .sidebar h2 {
            color: #495057;
            margin-bottom: 20px;
            font-size: 1.3em;
        }
        
        .commit-item {
            background: white;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            cursor: pointer;
            border: 2px solid transparent;
            transition: all 0.3s;
        }
        
        .commit-item:hover {
            border-color: #667eea;
            transform: translateX(5px);
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }
        
        .commit-item.active {
            border-color: #667eea;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        }
        
        .commit-hash {
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 12px;
            color: #6c757d;
            margin-bottom: 5px;
        }
        
        .commit-motivation {
            font-weight: 600;
            color: #212529;
            margin-bottom: 5px;
        }
        
        .commit-meta {
            font-size: 12px;
            color: #6c757d;
        }
        
        .confidence-badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
            margin-left: 5px;
        }
        
        .confidence-high { background: #d4edda; color: #155724; }
        .confidence-medium { background: #fff3cd; color: #856404; }
        .confidence-low { background: #f8d7da; color: #721c24; }
        
        .content-area {
            flex: 1;
            padding: 30px;
            overflow-y: auto;
        }
        
        .placeholder {
            text-align: center;
            color: #6c757d;
            font-size: 18px;
            margin-top: 50px;
        }
        
        .commit-detail {
            animation: fadeIn 0.3s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .detail-header {
            border-bottom: 3px solid #667eea;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        
        .detail-header h2 {
            color: #212529;
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .detail-header .meta {
            color: #6c757d;
            font-size: 14px;
        }
        
        .section {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 25px;
            border-left: 4px solid #667eea;
        }
        
        .section h3 {
            color: #495057;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .section-content {
            color: #212529;
            line-height: 1.8;
        }
        
        .subgoals {
            list-style: none;
            padding-left: 0;
        }
        
        .subgoals li {
            background: white;
            padding: 12px 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            border-left: 3px solid #28a745;
        }
        
        .subgoals li:before {
            content: "✓ ";
            color: #28a745;
            font-weight: bold;
            margin-right: 8px;
        }
        
        .component-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        
        .component-tag {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }
        
        .function-changes {
            display: grid;
            gap: 15px;
        }
        
        .function-card {
            background: white;
            padding: 15px;
            border-radius: 8px;
            border: 2px solid #dee2e6;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .function-card:hover {
            border-color: #667eea;
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }
        
        .function-name {
            font-family: 'Monaco', 'Courier New', monospace;
            font-weight: 600;
            color: #667eea;
            margin-bottom: 5px;
        }
        
        .function-file {
            font-size: 12px;
            color: #6c757d;
            margin-bottom: 8px;
        }
        
        .change-badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
        }
        
        .change-added { background: #d4edda; color: #155724; }
        .change-modified { background: #d1ecf1; color: #0c5460; }
        .change-deleted { background: #f8d7da; color: #721c24; }
        
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            backdrop-filter: blur(5px);
        }
        
        .modal-content {
            background: white;
            margin: 5% auto;
            padding: 30px;
            border-radius: 12px;
            max-width: 800px;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            animation: slideUp 0.3s;
        }
        
        @keyframes slideUp {
            from { opacity: 0; transform: translateY(50px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .close {
            float: right;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
            color: #6c757d;
            transition: color 0.3s;
        }
        
        .close:hover {
            color: #212529;
        }
        
        .timeline-item {
            background: white;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        """
    
    def _generate_commit_list(self) -> str:
        """Generate HTML for commit list"""
        html_parts = []
        
        for i, narrative in enumerate(self.narratives):
            confidence_class = self._get_confidence_class(narrative['confidence_score'])
            
            html_parts.append(f"""
                <div class="commit-item" data-index="{i}">
                    <div class="commit-hash">#{i+1} · {narrative['commit_hash'][:8]}</div>
                    <div class="commit-motivation">{self._escape_html(narrative['inferred_motivation'][:80])}</div>
                    <div class="commit-meta">
                        {len(narrative['function_changes'])} changes
                        <span class="confidence-badge {confidence_class}">
                            {int(narrative['confidence_score'] * 100)}%
                        </span>
                    </div>
                </div>
            """)
        
        return '\n'.join(html_parts)
    
    def _get_confidence_class(self, score: float) -> str:
        """Get CSS class for confidence score"""
        if score >= 0.7:
            return 'confidence-high'
        elif score >= 0.5:
            return 'confidence-medium'
        else:
            return 'confidence-low'
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
    
    def _get_javascript(self) -> str:
        """Get JavaScript code"""
        narratives_json = json.dumps(self.narratives)
        
        return f"""
        const narratives = {narratives_json};
        let currentView = 'list';
        
        // Initialize
        document.addEventListener('DOMContentLoaded', function() {{
            setupEventListeners();
            // Auto-select first commit
            if (narratives.length > 0) {{
                showCommitDetail(0);
            }}
        }});
        
        function setupEventListeners() {{
            // Commit item clicks
            document.querySelectorAll('.commit-item').forEach(item => {{
                item.addEventListener('click', function() {{
                    const index = parseInt(this.dataset.index);
                    showCommitDetail(index);
                    
                    // Update active state
                    document.querySelectorAll('.commit-item').forEach(i => i.classList.remove('active'));
                    this.classList.add('active');
                }});
            }});
            
            // Search box
            document.getElementById('searchBox').addEventListener('input', function(e) {{
                filterCommits(e.target.value);
            }});
            
            // Filter dropdown
            document.getElementById('filterType').addEventListener('change', function(e) {{
                filterByType(e.target.value);
            }});
            
            // Toggle view button
            document.getElementById('toggleView').addEventListener('click', toggleView);
            
            // Modal close
            document.querySelector('.close').addEventListener('click', function() {{
                document.getElementById('functionModal').style.display = 'none';
            }});
            
            window.addEventListener('click', function(e) {{
                const modal = document.getElementById('functionModal');
                if (e.target === modal) {{
                    modal.style.display = 'none';
                }}
            }});
        }}
        
        function showCommitDetail(index) {{
            const narrative = narratives[index];
            const detailDiv = document.getElementById('commitDetail');
            
            const confidenceClass = getConfidenceClass(narrative.confidence_score);
            
            let html = `
                <div class="detail-header">
                    <h2>${{escapeHtml(narrative.inferred_motivation)}}</h2>
                    <div class="meta">
                        <strong>Commit:</strong> ${{narrative.commit_hash}}
                        <span class="confidence-badge ${{confidenceClass}}">
                            Confidence: ${{Math.round(narrative.confidence_score * 100)}}%
                        </span>
                    </div>
                </div>
                
                <div class="section">
                    <h3>📖 Conceptual Story</h3>
                    <div class="section-content">
                        <pre style="white-space: pre-wrap; font-family: inherit;">${{escapeHtml(narrative.conceptual_story)}}</pre>
                    </div>
                </div>
            `;
            
            if (narrative.subgoals && narrative.subgoals.length > 0) {{
                html += `
                    <div class="section">
                        <h3>🎯 Subgoals</h3>
                        <ul class="subgoals">
                            ${{narrative.subgoals.map(goal => `<li>${{escapeHtml(goal)}}</li>`).join('')}}
                        </ul>
                    </div>
                `;
            }}
            
            if (narrative.affected_components && narrative.affected_components.length > 0) {{
                html += `
                    <div class="section">
                        <h3>🏗️ Affected Components</h3>
                        <div class="component-tags">
                            ${{narrative.affected_components.map(comp => 
                                `<span class="component-tag">${{escapeHtml(comp)}}</span>`
                            ).join('')}}
                        </div>
                    </div>
                `;
            }}
            
            html += `
                <div class="section">
                    <h3>🏛️ Architectural Impact</h3>
                    <div class="section-content">
                        ${{escapeHtml(narrative.architectural_impact)}}
                    </div>
                </div>
            `;
            
            if (narrative.function_changes && narrative.function_changes.length > 0) {{
                html += `
                    <div class="section">
                        <h3>⚙️ Function Changes (${{narrative.function_changes.length}})</h3>
                        <div class="function-changes">
                            ${{narrative.function_changes.map((fc, idx) => `
                                <div class="function-card" onclick="showFunctionHistory('${{escapeHtml(fc.function_name)}}', '${{escapeHtml(fc.filepath)}}')">
                                    <div class="function-name">${{escapeHtml(fc.function_name)}}</div>
                                    <div class="function-file">${{escapeHtml(fc.filepath)}}</div>
                                    <span class="change-badge change-${{fc.change_type}}">${{fc.change_type.toUpperCase()}}</span>
                                </div>
                            `).join('')}}
                        </div>
                    </div>
                `;
            }}
            
            if (narrative.original_message) {{
                html += `
                    <div class="section">
                        <h3>📝 Original Commit Message</h3>
                        <div class="section-content">
                            <pre style="white-space: pre-wrap; font-family: inherit;">${{escapeHtml(narrative.original_message)}}</pre>
                        </div>
                    </div>
                `;
            }}
            
            detailDiv.innerHTML = html;
        }}
        
        function showFunctionHistory(functionName, filepath) {{
            const history = [];
            
            narratives.forEach((narrative, idx) => {{
                narrative.function_changes.forEach(fc => {{
                    if (fc.function_name === functionName && fc.filepath === filepath) {{
                        history.push({{
                            index: idx,
                            commit: narrative.commit_hash,
                            change_type: fc.change_type,
                            motivation: narrative.inferred_motivation,
                            confidence: narrative.confidence_score
                        }});
                    }}
                }});
            }});
            
            let html = `
                <h2>History: ${{escapeHtml(functionName)}}</h2>
                <p style="color: #6c757d; margin-bottom: 20px;">in ${{escapeHtml(filepath)}}</p>
                <div style="margin-top: 20px;">
            `;
            
            if (history.length === 0) {{
                html += '<p>No history found for this function.</p>';
            }} else {{
                history.forEach(h => {{
                    const confidenceClass = getConfidenceClass(h.confidence);
                    html += `
                        <div class="timeline-item">
                            <div><strong>Commit #${{h.index + 1}}:</strong> ${{h.commit.substring(0, 8)}}</div>
                            <div style="margin: 10px 0;">
                                <span class="change-badge change-${{h.change_type}}">${{h.change_type.toUpperCase()}}</span>
                                <span class="confidence-badge ${{confidenceClass}}">${{Math.round(h.confidence * 100)}}%</span>
                            </div>
                            <div style="color: #495057;">${{escapeHtml(h.motivation)}}</div>
                        </div>
                    `;
                }});
            }}
            
            html += '</div>';
            
            document.getElementById('functionHistory').innerHTML = html;
            document.getElementById('functionModal').style.display = 'block';
        }}
        
        function filterCommits(searchTerm) {{
            const term = searchTerm.toLowerCase();
            document.querySelectorAll('.commit-item').forEach(item => {{
                const text = item.textContent.toLowerCase();
                item.style.display = text.includes(term) ? 'block' : 'none';
            }});
        }}
        
        function filterByType(type) {{
            document.querySelectorAll('.commit-item').forEach(item => {{
                const motivation = item.querySelector('.commit-motivation').textContent.toLowerCase();
                let show = false;
                
                if (type === 'all') {{
                    show = true;
                }} else if (type === 'feature' && (motivation.includes('feature') || motivation.includes('add') || motivation.includes('new'))) {{
                    show = true;
                }} else if (type === 'bugfix' && (motivation.includes('bug') || motivation.includes('fix'))) {{
                    show = true;
                }} else if (type === 'refactor' && motivation.includes('refactor')) {{
                    show = true;
                }} else if (type === 'test' && motivation.includes('test')) {{
                    show = true;
                }}
                
                item.style.display = show ? 'block' : 'none';
            }});
        }}
        
        function toggleView() {{
            // Placeholder for timeline view implementation
            alert('Timeline view coming soon!');
        }}
        
        function getConfidenceClass(score) {{
            if (score >= 0.7) return 'confidence-high';
            if (score >= 0.5) return 'confidence-medium';
            return 'confidence-low';
        }}
        
        function escapeHtml(text) {{
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }}
        """


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate HTML visualization')
    parser.add_argument('narratives_json', help='Path to narratives JSON file')
    parser.add_argument('--output', default='visualization.html', help='Output HTML file')
    
    args = parser.parse_args()
    
    generator = HTMLVisualizationGenerator(args.narratives_json)
    generator.generate_html(args.output)


if __name__ == '__main__':
    main()
