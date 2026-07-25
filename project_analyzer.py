#!/usr/bin/env python3
"""
TaxiTime Project Analyzer
=========================
Analyzes the entire TaxiTime taxi management platform and generates:
1. Module dependency diagrams
2. Component relationship diagrams  
3. Status report (working, broken, in-progress)
4. API endpoint mapping
5. Database schema visualization

Requirements:
    pip install graphviz matplotlib networkx

Usage:
    python project_analyzer.py
"""

import os
import re
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Set, Tuple, Optional

# Try to import visualization libraries
try:
    import graphviz
    HAS_GRAPHVIZ = True
except ImportError:
    HAS_GRAPHVIZ = False
    print("⚠️  graphviz not installed. Install with: pip install graphviz")

try:
    import networkx as nx
    import matplotlib.pyplot as plt
    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False
    print("⚠️  networkx/matplotlib not installed. Install with: pip install networkx matplotlib")


# Project root path
PROJECT_ROOT = Path(__file__).parent.parent


class ProjectAnalyzer:
    """Main analyzer class for TaxiTime project"""
    
    def __init__(self, root_path: Path):
        self.root = root_path
        self.components = {}
        self.dependencies = defaultdict(set)
        self.api_endpoints = defaultdict(list)
        self.issues = []
        self.todos = []
        self.in_progress = []
        self.working_features = []
        self.broken_features = []
        
        # Define project structure
        self.project_structure = {
            'backend': {
                'path': 'backend',
                'tech': 'Node.js/Express',
                'type': 'API Server'
            },
            'dispatch': {
                'path': 'frontend/dispatch',
                'tech': 'React + TypeScript + Vite',
                'type': 'Web App'
            },
            'super-admin': {
                'path': 'frontend/super-admin',
                'tech': 'React + JavaScript',
                'type': 'Web App'
            },
            'owner-panel': {
                'path': 'frontend/owner-panel',
                'tech': 'React + JavaScript',
                'type': 'Web App'
            },
            'driver-app': {
                'path': 'mobile/driver-app-v1',
                'tech': 'React Native + TypeScript',
                'type': 'Mobile App'
            },
            'passenger-app': {
                'path': 'mobile/passenger-app',
                'tech': 'React Native + TypeScript',
                'type': 'Mobile App'
            },
            'shared': {
                'path': 'shared',
                'tech': 'JavaScript/TypeScript',
                'type': 'Shared Library'
            }
        }
        
    def analyze(self):
        """Run full analysis"""
        print("🔍 Starting TaxiTime Project Analysis...")
        print("=" * 60)
        
        self._analyze_backend()
        self._analyze_frontend_apps()
        self._analyze_mobile_apps()
        self._analyze_shared()
        self._find_todos_and_issues()
        self._analyze_database_schema()
        self._check_feature_status()
        
        print("\n✅ Analysis complete!")
        
    def _analyze_backend(self):
        """Analyze backend structure"""
        print("\n📦 Analyzing Backend...")
        backend_path = self.root / 'backend'
        
        if not backend_path.exists():
            self.issues.append(('backend', 'Backend directory not found'))
            return
            
        # Analyze routes
        routes_path = backend_path / 'routes'
        if routes_path.exists():
            self._analyze_routes(routes_path)
            
        # Analyze services
        services_path = backend_path / 'services'
        if services_path.exists():
            self._analyze_services(services_path)
            
        # Analyze middleware
        middleware_path = backend_path / 'middleware'
        if middleware_path.exists():
            self._analyze_middleware(middleware_path)
            
        # Check server.js
        server_file = backend_path / 'server.js'
        if server_file.exists():
            self._analyze_server_file(server_file)
            
    def _analyze_routes(self, routes_path: Path):
        """Extract API endpoints from routes"""
        route_files = list(routes_path.glob('**/*.js'))
        
        for route_file in route_files:
            relative_path = route_file.relative_to(routes_path)
            module_name = str(relative_path).replace('.js', '').replace('/', '.')
            
            try:
                content = route_file.read_text(encoding='utf-8', errors='ignore')
                
                # Find route definitions
                patterns = [
                    r"router\.(get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]+)['\"]",
                    r"app\.(get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]+)['\"]"
                ]
                
                endpoints = []
                for pattern in patterns:
                    matches = re.findall(pattern, content)
                    for method, path in matches:
                        endpoints.append({
                            'method': method.upper(),
                            'path': path,
                            'file': str(relative_path)
                        })
                        
                if endpoints:
                    self.api_endpoints[module_name] = endpoints
                    
            except Exception as e:
                self.issues.append((str(route_file), f'Error reading: {e}'))
                
        print(f"   Found {len(self.api_endpoints)} route modules with {sum(len(e) for e in self.api_endpoints.values())} endpoints")
        
    def _analyze_services(self, services_path: Path):
        """Analyze backend services"""
        service_files = list(services_path.glob('**/*.js'))
        services = []
        
        for sf in service_files:
            name = sf.stem
            services.append(name)
            
            # Check for class definitions
            try:
                content = sf.read_text(encoding='utf-8', errors='ignore')
                if 'class ' in content:
                    class_match = re.search(r'class\s+(\w+)', content)
                    if class_match:
                        self.components[f'service:{class_match.group(1)}'] = {
                            'type': 'service',
                            'file': str(sf.relative_to(self.root)),
                            'status': 'active'
                        }
            except:
                pass
                
        print(f"   Found {len(services)} services")
        
    def _analyze_middleware(self, middleware_path: Path):
        """Analyze middleware"""
        middleware_files = list(middleware_path.glob('*.js'))
        print(f"   Found {len(middleware_files)} middleware modules")
        
    def _analyze_server_file(self, server_file: Path):
        """Analyze main server.js"""
        try:
            content = server_file.read_text(encoding='utf-8', errors='ignore')
            
            # Count socket events
            socket_events = len(re.findall(r"io\.on|socket\.on|\.emit\(", content))
            
            # Find feature flags
            feature_flags = re.findall(r"FEATURE_\w+", content)
            
            print(f"   Server.js: {len(content)} chars, {socket_events} socket references")
            if feature_flags:
                print(f"   Feature flags: {', '.join(set(feature_flags))}")
                
        except Exception as e:
            self.issues.append(('server.js', str(e)))
            
    def _analyze_frontend_apps(self):
        """Analyze frontend web applications"""
        print("\n🌐 Analyzing Frontend Apps...")
        
        frontends = ['dispatch', 'super-admin', 'owner-panel']
        
        for app in frontends:
            app_path = self.root / 'frontend' / app
            if app_path.exists():
                self._analyze_react_app(app, app_path)
            else:
                self.issues.append((app, f'Frontend app not found at {app_path}'))
                
    def _analyze_react_app(self, name: str, app_path: Path):
        """Analyze a React application"""
        src_path = app_path / 'src'
        
        if not src_path.exists():
            self.issues.append((name, 'src directory not found'))
            return
            
        # Count components, hooks, services
        components = list(src_path.glob('**/components/**/*.{js,jsx,tsx}'))
        hooks = list(src_path.glob('**/hooks/**/*.{js,ts}'))
        services = list(src_path.glob('**/services/**/*.{js,ts}'))
        contexts = list(src_path.glob('**/context*/**/*.{js,jsx,tsx}'))
        
        # Check for package.json
        pkg_file = app_path / 'package.json'
        deps = {}
        if pkg_file.exists():
            try:
                pkg_data = json.loads(pkg_file.read_text())
                deps = pkg_data.get('dependencies', {})
            except:
                pass
                
        self.components[name] = {
            'type': 'frontend',
            'components': len(components),
            'hooks': len(hooks),
            'services': len(services),
            'contexts': len(contexts),
            'dependencies': list(deps.keys())[:10],  # Top 10 deps
            'status': 'active'
        }
        
        print(f"   {name}: {len(components)} components, {len(hooks)} hooks, {len(services)} services")
        
    def _analyze_mobile_apps(self):
        """Analyze mobile applications"""
        print("\n📱 Analyzing Mobile Apps...")
        
        mobile_apps = [
            ('driver-app', 'mobile/driver-app-v1'),
            ('passenger-app', 'mobile/passenger-app')
        ]
        
        for name, path in mobile_apps:
            app_path = self.root / path
            if app_path.exists():
                self._analyze_react_native_app(name, app_path)
            else:
                self.issues.append((name, f'Mobile app not found at {path}'))
                
    def _analyze_react_native_app(self, name: str, app_path: Path):
        """Analyze a React Native application"""
        src_path = app_path / 'src'
        
        if not src_path.exists():
            self.issues.append((name, 'src directory not found'))
            return
            
        # Count screens, components, hooks, services
        screens = list(src_path.glob('**/screens/**/*.{tsx,jsx,js}'))
        components = list(src_path.glob('**/components/**/*.{tsx,jsx,js}'))
        hooks = list(src_path.glob('**/hooks/**/*.{ts,js}'))
        services = list(src_path.glob('**/services/**/*.{ts,js}'))
        contexts = list(src_path.glob('**/context/**/*.{tsx,jsx,ts,js}'))
        
        self.components[name] = {
            'type': 'mobile',
            'screens': len(screens),
            'components': len(components),
            'hooks': len(hooks),
            'services': len(services),
            'contexts': len(contexts),
            'status': 'active'
        }
        
        print(f"   {name}: {len(screens)} screens, {len(components)} components, {len(contexts)} contexts")
        
    def _analyze_shared(self):
        """Analyze shared resources"""
        print("\n🔧 Analyzing Shared Resources...")
        
        shared_path = self.root / 'shared'
        if not shared_path.exists():
            self.issues.append(('shared', 'Shared directory not found'))
            return
            
        files = list(shared_path.glob('**/*.{js,ts}'))
        print(f"   Found {len(files)} shared modules")
        
    def _find_todos_and_issues(self):
        """Find TODOs, FIXMEs, and issues in code"""
        print("\n🔎 Scanning for TODOs and Issues...")
        
        patterns = {
            'TODO': r'(?://|#|/\*)\s*TODO[:\s]+(.+?)(?:\*/|\n|$)',
            'FIXME': r'(?://|#|/\*)\s*FIXME[:\s]+(.+?)(?:\*/|\n|$)',
            'WIP': r'(?://|#|/\*)\s*WIP[:\s]+(.+?)(?:\*/|\n|$)',
            'HACK': r'(?://|#|/\*)\s*HACK[:\s]+(.+?)(?:\*/|\n|$)',
            'BUG': r'(?://|#|/\*)\s*BUG[:\s]+(.+?)(?:\*/|\n|$)',
        }
        
        search_paths = [
            self.root / 'backend',
            self.root / 'frontend',
            self.root / 'mobile',
            self.root / 'shared'
        ]
        
        findings = defaultdict(list)
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
                
            for ext in ['*.js', '*.ts', '*.tsx', '*.jsx']:
                for file_path in search_path.glob(f'**/{ext}'):
                    if 'node_modules' in str(file_path) or 'build' in str(file_path):
                        continue
                        
                    try:
                        content = file_path.read_text(encoding='utf-8', errors='ignore')
                        rel_path = str(file_path.relative_to(self.root))
                        
                        for marker, pattern in patterns.items():
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            for match in matches:
                                findings[marker].append({
                                    'file': rel_path,
                                    'message': match.strip()[:100]
                                })
                    except:
                        pass
                        
        for marker, items in findings.items():
            print(f"   {marker}: {len(items)} found")
            
        self.todos = findings.get('TODO', [])
        self.in_progress = findings.get('WIP', [])
        self.broken_features = findings.get('FIXME', []) + findings.get('BUG', [])
        
    def _analyze_database_schema(self):
        """Analyze Prisma schema"""
        print("\n🗄️ Analyzing Database Schema...")
        
        schema_path = self.root / 'backend' / 'prisma' / 'schema.prisma'
        if not schema_path.exists():
            self.issues.append(('database', 'Prisma schema not found'))
            return
            
        try:
            content = schema_path.read_text(encoding='utf-8', errors='ignore')
            
            # Find models
            models = re.findall(r'model\s+(\w+)\s*\{', content)
            
            # Find enums
            enums = re.findall(r'enum\s+(\w+)\s*\{', content)
            
            # Count relations
            relations = len(re.findall(r'@relation', content))
            
            self.components['database'] = {
                'type': 'database',
                'models': models,
                'model_count': len(models),
                'enum_count': len(enums),
                'relations': relations
            }
            
            print(f"   Found {len(models)} models, {len(enums)} enums, {relations} relations")
            
        except Exception as e:
            self.issues.append(('database', str(e)))
            
    def _check_feature_status(self):
        """Check status of major features"""
        print("\n✨ Checking Feature Status...")
        
        # Define features to check
        features = {
            'Authentication': {
                'files': ['backend/routes/auth.js', 'backend/middleware/auth.js'],
                'indicators': ['login', 'register', 'jwt', 'token']
            },
            'Job Management': {
                'files': ['backend/routes/dispatch.js'],
                'indicators': ['createJob', 'assignJob', 'completeJob']
            },
            'Real-time Tracking': {
                'files': ['backend/server.js', 'backend/services/trackingService.js'],
                'indicators': ['socket', 'location', 'emit']
            },
            'Payment Processing': {
                'files': ['backend/routes/payments.js', 'backend/services/paymentService.js'],
                'indicators': ['stripe', 'payment', 'charge']
            },
            'Zone Management': {
                'files': ['backend/routes/dispatch-zones.js', 'backend/services/zoneService.js'],
                'indicators': ['zone', 'geojson', 'boundary']
            },
            'Driver Shift': {
                'files': ['backend/routes/mobile/driver.js'],
                'indicators': ['shift', 'start', 'end', 'online']
            },
            'Tariff System': {
                'files': ['backend/routes/owner-tariffs.js'],
                'indicators': ['tariff', 'fare', 'pricing']
            },
            'Reports': {
                'files': ['backend/routes/reports.js', 'backend/services/reportService.js'],
                'indicators': ['report', 'analytics', 'stats']
            }
        }
        
        for feature_name, config in features.items():
            status = self._check_feature(feature_name, config)
            if status == 'working':
                self.working_features.append(feature_name)
            elif status == 'partial':
                self.in_progress.append({'feature': feature_name, 'status': 'partial'})
            else:
                self.broken_features.append({'feature': feature_name, 'status': 'missing'})
                
    def _check_feature(self, name: str, config: dict) -> str:
        """Check if a feature is implemented"""
        files_exist = 0
        indicators_found = 0
        
        for file_path in config['files']:
            full_path = self.root / file_path
            if full_path.exists():
                files_exist += 1
                try:
                    content = full_path.read_text(encoding='utf-8', errors='ignore').lower()
                    for indicator in config['indicators']:
                        if indicator.lower() in content:
                            indicators_found += 1
                except:
                    pass
                    
        if files_exist == len(config['files']) and indicators_found >= len(config['indicators']) // 2:
            return 'working'
        elif files_exist > 0:
            return 'partial'
        return 'missing'
        
    def generate_diagrams(self, output_dir: Path = None):
        """Generate all diagrams"""
        if output_dir is None:
            output_dir = self.root / 'docs' / 'diagrams'
            
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\n📊 Generating Diagrams in {output_dir}...")
        
        self._generate_system_architecture_diagram(output_dir)
        self._generate_component_diagram(output_dir)
        self._generate_api_diagram(output_dir)
        self._generate_database_diagram(output_dir)
        self._generate_status_report(output_dir)
        
    def _generate_system_architecture_diagram(self, output_dir: Path):
        """Generate high-level system architecture diagram"""
        if not HAS_GRAPHVIZ:
            self._generate_text_diagram(output_dir / 'system_architecture.txt', 'system')
            return
            
        dot = graphviz.Digraph('TaxiTime Architecture', format='png')
        dot.attr(rankdir='TB', splines='ortho')
        dot.attr('node', shape='box', style='rounded,filled')
        
        # Define clusters for each layer
        with dot.subgraph(name='cluster_clients') as c:
            c.attr(label='Client Layer', style='filled', color='lightblue')
            c.node('dispatch', 'Dispatch Panel\n(React + TS)', fillcolor='#61dafb')
            c.node('owner', 'Owner Panel\n(React)', fillcolor='#61dafb')
            c.node('admin', 'Super Admin\n(React)', fillcolor='#61dafb')
            c.node('driver_app', 'Driver App\n(React Native)', fillcolor='#20c997')
            c.node('passenger_app', 'Passenger App\n(React Native)', fillcolor='#20c997')
            
        with dot.subgraph(name='cluster_backend') as c:
            c.attr(label='Backend Layer', style='filled', color='lightyellow')
            c.node('api', 'REST API\n(Express)', fillcolor='#f0db4f')
            c.node('socket', 'Socket.IO\n(Real-time)', fillcolor='#ff6b6b')
            c.node('services', 'Business Services', fillcolor='#ffd43b')
            
        with dot.subgraph(name='cluster_data') as c:
            c.attr(label='Data Layer', style='filled', color='lightgreen')
            c.node('db', 'PostgreSQL\n(Prisma ORM)', fillcolor='#336791')
            c.node('cache', 'In-Memory Cache', fillcolor='#dc382d')
            
        # External services
        dot.node('maps', 'Google Maps API', shape='ellipse', fillcolor='#4285f4')
        dot.node('stripe', 'Stripe Payments', shape='ellipse', fillcolor='#6772e5')
        dot.node('firebase', 'Firebase/FCM', shape='ellipse', fillcolor='#ffca28')
        
        # Connections
        for client in ['dispatch', 'owner', 'admin', 'driver_app', 'passenger_app']:
            dot.edge(client, 'api', label='HTTP')
            dot.edge(client, 'socket', label='WS', style='dashed')
            
        dot.edge('api', 'services')
        dot.edge('socket', 'services')
        dot.edge('services', 'db')
        dot.edge('services', 'cache')
        dot.edge('services', 'maps', style='dashed')
        dot.edge('services', 'stripe', style='dashed')
        dot.edge('services', 'firebase', style='dashed')
        
        dot.render(str(output_dir / 'system_architecture'), cleanup=True)
        print("   ✓ System architecture diagram generated")
        
    def _generate_component_diagram(self, output_dir: Path):
        """Generate component relationship diagram"""
        if not HAS_GRAPHVIZ:
            self._generate_text_diagram(output_dir / 'components.txt', 'components')
            return
            
        dot = graphviz.Digraph('Components', format='png')
        dot.attr(rankdir='LR')
        
        # Backend components
        with dot.subgraph(name='cluster_backend') as c:
            c.attr(label='Backend Services', style='filled', color='#f8f9fa')
            
            services = [
                ('TrackingService', 'GPS/Location'),
                ('AutoDispatchService', 'Job Assignment'),
                ('QueueManagementService', 'Job Queue'),
                ('EarningsService', 'Driver Earnings'),
                ('ZoneService', 'Zone Detection'),
                ('PricingService', 'Fare Calculation'),
            ]
            
            for svc, desc in services:
                c.node(svc, f'{svc}\n{desc}', shape='component')
                
        # Route modules
        with dot.subgraph(name='cluster_routes') as c:
            c.attr(label='API Routes', style='filled', color='#e9ecef')
            
            routes = ['auth', 'dispatch', 'mobile/driver', 'owner', 'admin', 'payments']
            for route in routes:
                c.node(f'route_{route}', f'/api/{route}', shape='folder')
                
        # Connect routes to services
        dot.edge('route_dispatch', 'AutoDispatchService')
        dot.edge('route_dispatch', 'QueueManagementService')
        dot.edge('route_mobile/driver', 'TrackingService')
        dot.edge('route_mobile/driver', 'EarningsService')
        dot.edge('route_payments', 'EarningsService')
        
        dot.render(str(output_dir / 'components'), cleanup=True)
        print("   ✓ Component diagram generated")
        
    def _generate_api_diagram(self, output_dir: Path):
        """Generate API endpoint diagram"""
        content = []
        content.append("=" * 80)
        content.append("API ENDPOINT MAP")
        content.append("=" * 80)
        content.append("")
        
        # Group endpoints by category
        categories = {
            'Authentication': ['auth'],
            'Dispatch Operations': ['dispatch'],
            'Owner Management': ['owner'],
            'Admin Operations': ['admin'],
            'Mobile - Driver': ['mobile.driver'],
            'Mobile - Passenger': ['mobile.passenger'],
            'Payments': ['payments', 'dispatch-payments'],
        }
        
        for category, prefixes in categories.items():
            content.append(f"\n┌─ {category}")
            content.append("│")
            
            for module, endpoints in self.api_endpoints.items():
                if any(prefix in module for prefix in prefixes):
                    for ep in endpoints[:10]:  # Limit to 10 per module
                        method_icon = {'GET': '📖', 'POST': '📝', 'PUT': '✏️', 'DELETE': '🗑️', 'PATCH': '🔧'}.get(ep['method'], '📌')
                        content.append(f"│  {method_icon} {ep['method']:6} {ep['path']}")
                        
            content.append("│")
            content.append("└" + "─" * 40)
            
        # Write to file
        api_file = output_dir / 'api_endpoints.txt'
        api_file.write_text('\n'.join(content))
        print("   ✓ API endpoint map generated")
        
    def _generate_database_diagram(self, output_dir: Path):
        """Generate database schema diagram"""
        if 'database' not in self.components:
            return
            
        db_info = self.components['database']
        
        if HAS_GRAPHVIZ and db_info.get('models'):
            dot = graphviz.Digraph('Database Schema', format='png')
            dot.attr(rankdir='TB')
            dot.attr('node', shape='record', style='filled', fillcolor='#e8f4f8')
            
            # Core entities
            core_models = ['User', 'Job', 'companies', 'vehicles', 'zones', 'tariffs', 'shifts', 'payments']
            
            for model in db_info['models']:
                color = '#d4edda' if model in core_models else '#f8f9fa'
                dot.node(model, model, fillcolor=color)
                
            # Add known relationships
            relationships = [
                ('User', 'companies', 'belongs to'),
                ('User', 'shifts', 'has many'),
                ('vehicles', 'companies', 'belongs to'),
                ('Job', 'companies', 'belongs to'),
                ('Job', 'User', 'assigned to'),
                ('Job', 'vehicles', 'uses'),
                ('zones', 'companies', 'belongs to'),
                ('tariffs', 'companies', 'belongs to'),
                ('shifts', 'vehicles', 'uses'),
                ('payments', 'Job', 'for'),
            ]
            
            for src, dest, label in relationships:
                if src in db_info['models'] and dest in db_info['models']:
                    dot.edge(src, dest, label=label, fontsize='10')
                    
            dot.render(str(output_dir / 'database_schema'), cleanup=True)
            print("   ✓ Database schema diagram generated")
        else:
            # Text-based diagram
            content = ["DATABASE SCHEMA", "=" * 40, ""]
            content.append(f"Total Models: {db_info.get('model_count', 0)}")
            content.append(f"Total Enums: {db_info.get('enum_count', 0)}")
            content.append(f"Relations: {db_info.get('relations', 0)}")
            content.append("\nModels:")
            for model in db_info.get('models', []):
                content.append(f"  • {model}")
            
            (output_dir / 'database_schema.txt').write_text('\n'.join(content))
            print("   ✓ Database schema (text) generated")
            
    def _generate_status_report(self, output_dir: Path):
        """Generate comprehensive status report"""
        report = []
        report.append("=" * 80)
        report.append("TAXITIME PROJECT STATUS REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        
        # Working Features
        report.append("\n" + "─" * 40)
        report.append("✅ WORKING FEATURES")
        report.append("─" * 40)
        for feature in self.working_features:
            report.append(f"  ✓ {feature}")
            
        # In Progress
        report.append("\n" + "─" * 40)
        report.append("🔄 IN PROGRESS / PARTIAL")
        report.append("─" * 40)
        for item in self.in_progress:
            if isinstance(item, dict):
                report.append(f"  ⚡ {item.get('feature', item.get('message', str(item)))}")
            else:
                report.append(f"  ⚡ {item}")
                
        # Issues / Broken
        report.append("\n" + "─" * 40)
        report.append("❌ ISSUES / NOT WORKING")
        report.append("─" * 40)
        for item in self.broken_features[:20]:  # Limit to 20
            if isinstance(item, dict):
                report.append(f"  ✗ {item.get('feature', item.get('message', str(item)))}")
            else:
                report.append(f"  ✗ {item}")
                
        # TODOs
        report.append("\n" + "─" * 40)
        report.append(f"📝 TODOs ({len(self.todos)} total)")
        report.append("─" * 40)
        for todo in self.todos[:15]:  # Limit to 15
            file_name = Path(todo['file']).name
            report.append(f"  [{file_name}] {todo['message'][:60]}...")
            
        # Component Summary
        report.append("\n" + "─" * 40)
        report.append("📦 COMPONENT SUMMARY")
        report.append("─" * 40)
        for name, info in self.components.items():
            if info['type'] == 'frontend':
                report.append(f"  {name}: {info['components']} components, {info['hooks']} hooks")
            elif info['type'] == 'mobile':
                report.append(f"  {name}: {info['screens']} screens, {info['components']} components")
            elif info['type'] == 'database':
                report.append(f"  {name}: {info['model_count']} models, {info['relations']} relations")
                
        # Issues
        if self.issues:
            report.append("\n" + "─" * 40)
            report.append("⚠️ WARNINGS")
            report.append("─" * 40)
            for location, issue in self.issues[:10]:
                report.append(f"  [{location}] {issue}")
                
        # API Summary
        report.append("\n" + "─" * 40)
        report.append("🌐 API SUMMARY")
        report.append("─" * 40)
        total_endpoints = sum(len(e) for e in self.api_endpoints.values())
        report.append(f"  Total Route Modules: {len(self.api_endpoints)}")
        report.append(f"  Total Endpoints: {total_endpoints}")
        
        # Write report
        report_file = output_dir / 'status_report.txt'
        report_file.write_text('\n'.join(report))
        print("   ✓ Status report generated")
        
        # Also print summary to console
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"✅ Working Features: {len(self.working_features)}")
        print(f"🔄 In Progress: {len(self.in_progress)}")
        print(f"❌ Issues Found: {len(self.broken_features)}")
        print(f"📝 TODOs: {len(self.todos)}")
        print(f"📦 Components: {len(self.components)}")
        print(f"🌐 API Endpoints: {total_endpoints}")
        
    def _generate_text_diagram(self, output_path: Path, diagram_type: str):
        """Generate text-based diagram when graphviz is not available"""
        if diagram_type == 'system':
            content = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                         TAXITIME SYSTEM ARCHITECTURE                            ║
╠════════════════════════════════════════════════════════════════════════════════╣
║                                                                                 ║
║  ┌─────────────────────────────────────────────────────────────────────────┐   ║
║  │                           CLIENT LAYER                                   │   ║
║  │                                                                          │   ║
║  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────────────┐│   ║
║  │  │ Super Admin │ │ Owner Panel │ │  Dispatch   │ │    Mobile Apps      ││   ║
║  │  │   (React)   │ │   (React)   │ │ (React+TS)  │ │ Driver | Passenger  ││   ║
║  │  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └─────────┬───────────┘│   ║
║  └─────────┼───────────────┼───────────────┼───────────────────┼───────────┘   ║
║            │               │               │                   │               ║
║            └───────────────┴───────┬───────┴───────────────────┘               ║
║                                    │                                            ║
║                              HTTP / WebSocket                                   ║
║                                    │                                            ║
║  ┌─────────────────────────────────▼───────────────────────────────────────┐   ║
║  │                          BACKEND LAYER                                   │   ║
║  │                                                                          │   ║
║  │  ┌──────────────────────────────────────────────────────────────────┐   │   ║
║  │  │                    Node.js + Express Server                       │   │   ║
║  │  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │   │   ║
║  │  │  │  REST API  │  │ Socket.IO  │  │  Services  │  │ Middleware │  │   │   ║
║  │  │  │  Routes    │  │ Real-time  │  │   Layer    │  │   Layer    │  │   │   ║
║  │  │  └────────────┘  └────────────┘  └────────────┘  └────────────┘  │   │   ║
║  │  └──────────────────────────────────────────────────────────────────┘   │   ║
║  └─────────────────────────────────┬───────────────────────────────────────┘   ║
║                                    │                                            ║
║  ┌─────────────────────────────────▼───────────────────────────────────────┐   ║
║  │                           DATA LAYER                                     │   ║
║  │  ┌──────────────────────┐           ┌──────────────────────────────┐    │   ║
║  │  │     PostgreSQL       │           │     External Services        │    │   ║
║  │  │    (Prisma ORM)      │           │  • Google Maps API           │    │   ║
║  │  │                      │           │  • Stripe Payments           │    │   ║
║  │  │  50+ Database Models │           │  • Firebase/FCM              │    │   ║
║  │  └──────────────────────┘           └──────────────────────────────┘    │   ║
║  └─────────────────────────────────────────────────────────────────────────┘   ║
║                                                                                 ║
╚════════════════════════════════════════════════════════════════════════════════╝
"""
        elif diagram_type == 'components':
            content = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                           COMPONENT RELATIONSHIPS                               ║
╠════════════════════════════════════════════════════════════════════════════════╣
║                                                                                 ║
║   BACKEND SERVICES                          FRONTEND APPS                       ║
║   ┌────────────────────────┐                ┌────────────────────────┐         ║
║   │ • TrackingService      │◄───────────────│ Dispatch Panel         │         ║
║   │ • AutoDispatchService  │                │  - Real-time Map       │         ║
║   │ • QueueManagement      │                │  - Job Management      │         ║
║   │ • EarningsService      │                │  - Driver Tracking     │         ║
║   │ • ZoneService          │                └────────────────────────┘         ║
║   │ • PricingService       │                                                   ║
║   │ • PaymentService       │                ┌────────────────────────┐         ║
║   └────────────────────────┘◄───────────────│ Owner Panel            │         ║
║              │                              │  - Fleet Management    │         ║
║              │                              │  - Driver Management   │         ║
║              ▼                              │  - Tariff Config       │         ║
║   ┌────────────────────────┐                └────────────────────────┘         ║
║   │ API ROUTES             │                                                   ║
║   │ • /api/auth            │                ┌────────────────────────┐         ║
║   │ • /api/dispatch        │◄───────────────│ Super Admin            │         ║
║   │ • /api/mobile/driver   │                │  - Platform Config     │         ║
║   │ • /api/owner           │                │  - Company Management  │         ║
║   │ • /api/admin           │                └────────────────────────┘         ║
║   │ • /api/payments        │                                                   ║
║   └────────────────────────┘                MOBILE APPS                        ║
║              │                              ┌────────────────────────┐         ║
║              ▼                              │ Driver App             │         ║
║   ┌────────────────────────┐                │  - Job Accept/Reject   │         ║
║   │ SOCKET.IO EVENTS       │◄───────────────│  - GPS Tracking        │         ║
║   │ • driver:connect       │                │  - Shift Management    │         ║
║   │ • job:offer            │                │  - Payment Collection  │         ║
║   │ • location:update      │                └────────────────────────┘         ║
║   │ • status:change        │                                                   ║
║   └────────────────────────┘                ┌────────────────────────┐         ║
║                                             │ Passenger App          │         ║
║                                             │  - Ride Booking        │         ║
║                                             │  - Driver Tracking     │         ║
║                                             │  - Payments            │         ║
║                                             └────────────────────────┘         ║
║                                                                                 ║
╚════════════════════════════════════════════════════════════════════════════════╝
"""
        else:
            content = "Diagram not available"
            
        output_path.write_text(content)
        print(f"   ✓ {diagram_type} diagram (text) generated")


def main():
    """Main entry point"""
    print("""
╔════════════════════════════════════════════════════════════════════════════════╗
║                     TAXITIME PROJECT ANALYZER v1.0                              ║
║                                                                                 ║
║  This tool analyzes the entire TaxiTime taxi management platform and           ║
║  generates module diagrams, status reports, and identifies issues.             ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Check for visualization libraries
    if not HAS_GRAPHVIZ:
        print("\n💡 TIP: Install graphviz for visual diagrams: pip install graphviz")
    if not HAS_NETWORKX:
        print("💡 TIP: Install networkx for graph analysis: pip install networkx matplotlib")
        
    # Initialize analyzer
    analyzer = ProjectAnalyzer(PROJECT_ROOT)
    
    # Run analysis
    analyzer.analyze()
    
    # Generate diagrams
    analyzer.generate_diagrams()
    
    print("\n" + "=" * 60)
    print("📁 Output files saved to: docs/diagrams/")
    print("=" * 60)
    print("\nFiles generated:")
    print("  • system_architecture.png (or .txt)")
    print("  • components.png (or .txt)")
    print("  • api_endpoints.txt")
    print("  • database_schema.png (or .txt)")
    print("  • status_report.txt")


if __name__ == '__main__':
    main()
