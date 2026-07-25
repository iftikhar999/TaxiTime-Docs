#!/usr/bin/env python3
"""
TaxiTime Detailed Module Diagrams
=================================
Generates detailed diagrams for:
1. Dispatch Panel Architecture
2. Driver App Architecture  
3. Backend Server Architecture
4. Communication Flow between all components

Requirements: pip install graphviz
"""

import graphviz
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / 'diagrams'
OUTPUT_DIR.mkdir(exist_ok=True)


def create_dispatch_diagram():
    """Create Dispatch Panel architecture diagram"""
    dot = graphviz.Digraph('Dispatch Panel', format='png')
    dot.attr(rankdir='TB', splines='polyline', nodesep='0.5', ranksep='0.8')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='11')
    dot.attr('edge', fontsize='9')
    
    # Title
    dot.node('title', 'DISPATCH PANEL ARCHITECTURE\n(React + TypeScript + Vite)', 
             shape='none', fontsize='16', fontcolor='#1e40af')
    
    # Main App Entry
    with dot.subgraph(name='cluster_entry') as c:
        c.attr(label='Entry Point', style='filled', color='#dbeafe')
        c.node('App', 'App.tsx\n(Main Component)', fillcolor='#93c5fd')
        c.node('main', 'main.tsx\n(Root Render)', fillcolor='#93c5fd')
    
    # Providers Layer
    with dot.subgraph(name='cluster_providers') as c:
        c.attr(label='Providers / Context', style='filled', color='#fef3c7')
        c.node('ThemeCtx', 'ThemeContext', fillcolor='#fcd34d')
        c.node('AuthProvider', 'Auth Provider', fillcolor='#fcd34d')
        c.node('SocketProvider', 'Socket Provider', fillcolor='#fcd34d')
        c.node('JobProvider', 'Job State Provider', fillcolor='#fcd34d')
    
    # Components Layer
    with dot.subgraph(name='cluster_components') as c:
        c.attr(label='UI Components', style='filled', color='#dcfce7')
        
        # Layout
        c.node('Layout', 'Layout\nComponents', fillcolor='#86efac')
        
        # Job Components
        c.node('JobBoard', 'JobBoard.tsx\n(Job List)', fillcolor='#4ade80')
        c.node('JobComposer', 'JobComposer.tsx\n(Create Job)', fillcolor='#4ade80')
        c.node('JobDetails', 'JobDetailsModal.tsx\n(Job Info)', fillcolor='#4ade80')
        c.node('ConfirmAssign', 'ConfirmAssignment\nModal.tsx', fillcolor='#4ade80')
        
        # Map Components  
        c.node('DispatchMap', 'DispatchMap.tsx\n(Main Map)', fillcolor='#22d3ee')
        c.node('MapContainer', 'MapContainer.tsx', fillcolor='#22d3ee')
        
        # Driver Components
        c.node('DriverList', 'Driver\nComponents', fillcolor='#a78bfa')
        c.node('DriverVideo', 'DriverVideoPanel.tsx', fillcolor='#a78bfa')
        
        # Zone Components
        c.node('ZoneComps', 'Zone\nComponents', fillcolor='#f472b6')
        
        # Admin/Settings
        c.node('AdminComps', 'Admin\nComponents', fillcolor='#fb923c')
        c.node('Settings', 'Settings\nComponents', fillcolor='#fb923c')
        
    # Services Layer
    with dot.subgraph(name='cluster_services') as c:
        c.attr(label='Services Layer', style='filled', color='#fee2e2')
        c.node('api', 'api.ts\n(HTTP Client)', fillcolor='#fca5a5')
        c.node('authSvc', 'authService.ts', fillcolor='#fca5a5')
        c.node('jobSvc', 'jobService.ts', fillcolor='#fca5a5')
        c.node('socketSvc', 'socket.ts\n(WebSocket)', fillcolor='#f87171')
        c.node('zoneSvc', 'zoneService.ts', fillcolor='#fca5a5')
        c.node('geoSvc', 'geocodingService.ts', fillcolor='#fca5a5')
        c.node('custSvc', 'customerService.ts', fillcolor='#fca5a5')
        c.node('timerSync', 'timerSync.ts', fillcolor='#fca5a5')
    
    # State Management
    with dot.subgraph(name='cluster_state') as c:
        c.attr(label='State Management', style='filled', color='#e0e7ff')
        c.node('store', 'store/\n(Redux/Zustand)', fillcolor='#a5b4fc')
        c.node('hooks', 'hooks/\n(Custom Hooks)', fillcolor='#a5b4fc')
    
    # External
    with dot.subgraph(name='cluster_external') as c:
        c.attr(label='External', style='filled', color='#f3f4f6')
        c.node('Backend', 'Backend API\n:3000', shape='cylinder', fillcolor='#6b7280', fontcolor='white')
        c.node('GoogleMaps', 'Google Maps\nAPI', shape='ellipse', fillcolor='#4285f4', fontcolor='white')
    
    # Connections
    dot.edge('main', 'App')
    dot.edge('App', 'ThemeCtx')
    dot.edge('App', 'AuthProvider')
    dot.edge('AuthProvider', 'SocketProvider')
    dot.edge('SocketProvider', 'JobProvider')
    
    dot.edge('JobProvider', 'Layout')
    dot.edge('Layout', 'JobBoard')
    dot.edge('Layout', 'DispatchMap')
    dot.edge('Layout', 'DriverList')
    
    dot.edge('JobBoard', 'JobDetails')
    dot.edge('JobBoard', 'JobComposer')
    dot.edge('JobBoard', 'ConfirmAssign')
    
    dot.edge('DispatchMap', 'MapContainer')
    dot.edge('DispatchMap', 'ZoneComps')
    
    # Services connections
    dot.edge('JobComposer', 'jobSvc', style='dashed')
    dot.edge('JobComposer', 'geoSvc', style='dashed')
    dot.edge('JobComposer', 'custSvc', style='dashed')
    dot.edge('DispatchMap', 'GoogleMaps', style='dashed')
    dot.edge('DriverList', 'socketSvc', style='dashed')
    
    dot.edge('api', 'Backend')
    dot.edge('socketSvc', 'Backend', label='WebSocket')
    dot.edge('authSvc', 'api')
    dot.edge('jobSvc', 'api')
    dot.edge('zoneSvc', 'api')
    
    dot.render(str(OUTPUT_DIR / 'dispatch_architecture'), cleanup=True)
    print("✓ Dispatch Panel diagram generated")


def create_driver_app_diagram():
    """Create Driver App architecture diagram"""
    dot = graphviz.Digraph('Driver App', format='png')
    dot.attr(rankdir='TB', splines='polyline', nodesep='0.5', ranksep='0.7')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='11')
    dot.attr('edge', fontsize='9')
    
    # Title
    dot.node('title', 'DRIVER APP ARCHITECTURE\n(React Native + TypeScript)', 
             shape='none', fontsize='16', fontcolor='#059669')
    
    # Entry Point
    with dot.subgraph(name='cluster_entry') as c:
        c.attr(label='Entry Point', style='filled', color='#d1fae5')
        c.node('AppTsx', 'App.tsx\n(Root)', fillcolor='#6ee7b7')
        c.node('index', 'index.js', fillcolor='#6ee7b7')
    
    # Context Providers (Nested)
    with dot.subgraph(name='cluster_context') as c:
        c.attr(label='Context Providers (Nested)', style='filled', color='#fef3c7')
        c.node('AuthCtx', 'AuthContext\n(User/Token)', fillcolor='#fcd34d')
        c.node('ShiftCtx', 'ShiftContext\n(Shift State)', fillcolor='#fbbf24')
        c.node('LocationCtx', 'LocationContext\n(GPS Tracking)', fillcolor='#f59e0b')
        c.node('ZoneCtx', 'ZoneContext\n(Current Zone)', fillcolor='#d97706')
        c.node('JobCtx', 'JobContext\n(2659 lines!)\n⚠️ LARGE', fillcolor='#dc2626', fontcolor='white')
        c.node('JobQueueCtx', 'JobQueueContext\n(Job Offers)', fillcolor='#b91c1c', fontcolor='white')
    
    # Navigation
    with dot.subgraph(name='cluster_nav') as c:
        c.attr(label='Navigation', style='filled', color='#e0e7ff')
        c.node('NavContainer', 'Navigation\nContainer', fillcolor='#a5b4fc')
        c.node('AuthNav', 'Auth Navigator', fillcolor='#818cf8')
        c.node('MainNav', 'Main Navigator', fillcolor='#818cf8')
    
    # Screens
    with dot.subgraph(name='cluster_screens') as c:
        c.attr(label='Screens', style='filled', color='#dcfce7')
        
        # Auth Screens
        c.node('LoginScreen', 'LoginScreen', fillcolor='#86efac')
        
        # Home Screens
        c.node('HomeScreen', 'HomeScreen.tsx\n(Dashboard)', fillcolor='#4ade80')
        c.node('LocationMap', 'LocationMap.tsx', fillcolor='#4ade80')
        
        # Job Screens
        c.node('JobOffer', 'JobOfferScreen', fillcolor='#22d3ee')
        c.node('ActiveJob', 'ActiveJobScreen', fillcolor='#22d3ee')
        c.node('JobDetails', 'JobDetailsScreen', fillcolor='#22d3ee')
        
        # Shift Screens
        c.node('ShiftScreen', 'ShiftScreen', fillcolor='#a78bfa')
        c.node('VehicleSelect', 'VehicleSelect', fillcolor='#a78bfa')
        
        # Zone Screens
        c.node('ZoneScreen', 'ZoneScreen', fillcolor='#f472b6')
        c.node('TariffSelect', 'TariffSelectScreen', fillcolor='#f472b6')
    
    # Services
    with dot.subgraph(name='cluster_services') as c:
        c.attr(label='Services Layer', style='filled', color='#fee2e2')
        c.node('httpClient', 'httpClient.ts\n(Axios)', fillcolor='#fca5a5')
        c.node('driverSvc', 'driverService.ts', fillcolor='#fca5a5')
        c.node('authSvc', 'authService.ts', fillcolor='#fca5a5')
        c.node('driverSocket', 'driverSocket.ts\n(Socket.IO)', fillcolor='#f87171')
        c.node('locationSvc', 'locationService.ts', fillcolor='#fca5a5')
        c.node('zoneSvc', 'zoneService.ts', fillcolor='#fca5a5')
        c.node('jobProcessor', 'jobProcessor.ts', fillcolor='#fca5a5')
        c.node('foregroundSvc', 'foregroundService.ts\n(Background)', fillcolor='#ef4444')
        c.node('appState', 'appStateService.ts', fillcolor='#fca5a5')
        c.node('apiReqMgr', 'apiRequestManager.ts\n(Caching) ✨NEW', fillcolor='#10b981')
        c.node('optSocket', 'optimizedSocketEmitter.ts\n(Batching) ✨NEW', fillcolor='#10b981')
    
    # Utilities
    with dot.subgraph(name='cluster_utils') as c:
        c.attr(label='Utilities', style='filled', color='#f3e8ff')
        c.node('enhancedTimer', 'enhancedJobTimer.ts\n(Fare Calculation)', fillcolor='#c4b5fd')
        c.node('haversine', 'haversineDistance.ts', fillcolor='#c4b5fd')
        c.node('storage', 'AsyncStorage\n(Persistence)', fillcolor='#c4b5fd')
    
    # Hooks
    with dot.subgraph(name='cluster_hooks') as c:
        c.attr(label='Custom Hooks', style='filled', color='#fce7f3')
        c.node('useThrottledLoc', 'useThrottledLocation\n✨NEW', fillcolor='#10b981')
        c.node('useOptTimer', 'useOptimizedTimer\n✨NEW', fillcolor='#10b981')
        c.node('useActiveJob', 'useActiveJob', fillcolor='#f9a8d4')
        c.node('useDriverLoc', 'useDriverLocation', fillcolor='#f9a8d4')
    
    # External
    with dot.subgraph(name='cluster_external') as c:
        c.attr(label='External', style='filled', color='#f3f4f6')
        c.node('Backend', 'Backend API\n:3000', shape='cylinder', fillcolor='#6b7280', fontcolor='white')
        c.node('GoogleMaps', 'Google Maps\nSDK', shape='ellipse', fillcolor='#4285f4', fontcolor='white')
        c.node('GPS', 'Device GPS', shape='ellipse', fillcolor='#22c55e', fontcolor='white')
    
    # Connections - Context chain
    dot.edge('index', 'AppTsx')
    dot.edge('AppTsx', 'AuthCtx')
    dot.edge('AuthCtx', 'ShiftCtx', label='nested')
    dot.edge('ShiftCtx', 'LocationCtx', label='nested')
    dot.edge('LocationCtx', 'ZoneCtx', label='nested')
    dot.edge('ZoneCtx', 'JobCtx', label='nested')
    dot.edge('JobCtx', 'JobQueueCtx', label='nested')
    dot.edge('JobQueueCtx', 'NavContainer')
    
    # Navigation
    dot.edge('NavContainer', 'AuthNav')
    dot.edge('NavContainer', 'MainNav')
    dot.edge('AuthNav', 'LoginScreen')
    dot.edge('MainNav', 'HomeScreen')
    dot.edge('MainNav', 'ActiveJob')
    dot.edge('MainNav', 'ShiftScreen')
    
    # Screen dependencies
    dot.edge('HomeScreen', 'LocationMap')
    dot.edge('HomeScreen', 'JobOffer', style='dashed')
    dot.edge('JobOffer', 'ActiveJob', label='accept')
    
    # Services to Backend
    dot.edge('httpClient', 'Backend')
    dot.edge('driverSocket', 'Backend', label='WebSocket')
    dot.edge('driverSvc', 'httpClient')
    dot.edge('driverSvc', 'apiReqMgr', style='dashed', label='caching')
    
    # Location flow
    dot.edge('GPS', 'locationSvc')
    dot.edge('locationSvc', 'LocationCtx')
    dot.edge('LocationCtx', 'driverSocket', label='emit location')
    
    # Services to Context
    dot.edge('jobProcessor', 'JobCtx', style='dashed')
    dot.edge('zoneSvc', 'ZoneCtx', style='dashed')
    
    # Map
    dot.edge('LocationMap', 'GoogleMaps')
    
    dot.render(str(OUTPUT_DIR / 'driver_app_architecture'), cleanup=True)
    print("✓ Driver App diagram generated")


def create_backend_diagram():
    """Create Backend Server architecture diagram"""
    dot = graphviz.Digraph('Backend Server', format='png')
    dot.attr(rankdir='TB', splines='polyline', nodesep='0.6', ranksep='0.8')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='11')
    dot.attr('edge', fontsize='9')
    
    # Title
    dot.node('title', 'BACKEND SERVER ARCHITECTURE\n(Node.js + Express + Socket.IO)', 
             shape='none', fontsize='16', fontcolor='#7c3aed')
    
    # Entry Point
    with dot.subgraph(name='cluster_entry') as c:
        c.attr(label='Entry Point', style='filled', color='#ede9fe')
        c.node('server', 'server.js\n(92KB)\nMain Entry', fillcolor='#a78bfa')
        c.node('express', 'Express App', fillcolor='#8b5cf6', fontcolor='white')
        c.node('socketio', 'Socket.IO\nServer', fillcolor='#7c3aed', fontcolor='white')
    
    # Middleware
    with dot.subgraph(name='cluster_middleware') as c:
        c.attr(label='Middleware Layer', style='filled', color='#fef3c7')
        c.node('helmet', 'Helmet\n(Security)', fillcolor='#fcd34d')
        c.node('cors', 'CORS', fillcolor='#fcd34d')
        c.node('auth_mw', 'Auth Middleware\n(JWT)', fillcolor='#fcd34d')
        c.node('rateLimit', 'Rate Limiter', fillcolor='#fcd34d')
        c.node('perfLogger', 'Performance\nLogger', fillcolor='#fcd34d')
        c.node('prismaLogger', 'Prisma\nLogger', fillcolor='#fcd34d')
    
    # API Routes
    with dot.subgraph(name='cluster_routes') as c:
        c.attr(label='API Routes (/api/*)', style='filled', color='#dbeafe')
        
        # Auth
        c.node('auth_route', '/auth\nLogin/Register', fillcolor='#93c5fd')
        
        # Dispatch routes
        c.node('dispatch_route', '/dispatch\n(Jobs/Drivers)', fillcolor='#60a5fa')
        c.node('dispatch_zones', '/dispatch/zones', fillcolor='#60a5fa')
        
        # Mobile routes
        c.node('mobile_driver', '/mobile/driver\n(Driver API)', fillcolor='#3b82f6', fontcolor='white')
        c.node('mobile_passenger', '/mobile/passenger', fillcolor='#3b82f6', fontcolor='white')
        
        # Owner routes
        c.node('owner_route', '/owner/*\n(Owner Panel)', fillcolor='#2563eb', fontcolor='white')
        
        # Admin routes
        c.node('admin_route', '/admin/*\n(Super Admin)', fillcolor='#1d4ed8', fontcolor='white')
        
        # Other routes
        c.node('other_routes', 'payments, vehicles,\nreports, webhooks', fillcolor='#93c5fd')
    
    # Services Layer
    with dot.subgraph(name='cluster_services') as c:
        c.attr(label='Services Layer', style='filled', color='#dcfce7')
        
        # Core Services
        c.node('trackingSvc', 'TrackingService\n(GPS Tracking)', fillcolor='#4ade80')
        c.node('autoDispatch', 'AutoDispatchService\n(Job Assignment)', fillcolor='#4ade80')
        c.node('queueMgmt', 'QueueManagement\nService', fillcolor='#4ade80')
        c.node('earningsSvc', 'EarningsService', fillcolor='#4ade80')
        
        # Zone Services
        c.node('zoneSvc', 'ZoneDetection\nService', fillcolor='#22d3ee')
        c.node('zoneCacheSvc', 'ZoneCache\nService', fillcolor='#22d3ee')
        
        # Pricing Services
        c.node('pricingSvc', 'PricingService\n(Fare Calc)', fillcolor='#f472b6')
        c.node('fareCalcSvc', 'FareCalculation\nService', fillcolor='#f472b6')
        
        # Payment Services
        c.node('stripeSvc', 'StripeService', fillcolor='#6366f1', fontcolor='white')
        c.node('compStripe', 'CompanyStripe\nService', fillcolor='#6366f1', fontcolor='white')
        
        # Job Services
        c.node('jobSvc', 'JobService', fillcolor='#fb923c')
        c.node('jobStateMachine', 'JobStateMachine\n(Status Flow)', fillcolor='#fb923c')
        c.node('jobAudit', 'JobAuditService', fillcolor='#fb923c')
        
        # Other Services
        c.node('notifSvc', 'NotificationService\n🔄 IN PROGRESS', fillcolor='#fbbf24')
        c.node('routingSvc', 'RoutingService', fillcolor='#86efac')
        c.node('cronMgr', 'CronManager\n(Scheduled Jobs)', fillcolor='#a78bfa')
    
    # Socket Handlers
    with dot.subgraph(name='cluster_socket') as c:
        c.attr(label='Socket.IO Events', style='filled', color='#fee2e2')
        c.node('driverConnect', 'driver:connect\ndriver:disconnect', fillcolor='#fca5a5')
        c.node('locationUpdate', 'driver:location-update', fillcolor='#fca5a5')
        c.node('statusChange', 'driver:status-change\ndriver:go-online/offline', fillcolor='#fca5a5')
        c.node('jobEvents', 'job:new\njob:assigned\njob:accepted\njob:completed', fillcolor='#f87171')
        c.node('dispatchEvents', 'dispatch:refresh\nzone:driver-update', fillcolor='#f87171')
        c.node('enhancedHandlers', 'enhanced\nDriverStatus\nHandlers.js', fillcolor='#ef4444', fontcolor='white')
    
    # Data Layer
    with dot.subgraph(name='cluster_data') as c:
        c.attr(label='Data Layer', style='filled', color='#f3e8ff')
        c.node('prisma', 'Prisma ORM\n(lib/prisma.js)', fillcolor='#c4b5fd')
        c.node('postgres', 'PostgreSQL\n(64 models)', shape='cylinder', fillcolor='#336791', fontcolor='white')
    
    # External Services
    with dot.subgraph(name='cluster_external') as c:
        c.attr(label='External Services', style='filled', color='#f3f4f6')
        c.node('stripe', 'Stripe\nPayments', shape='ellipse', fillcolor='#6772e5', fontcolor='white')
        c.node('googleMaps', 'Google Maps\nDirections', shape='ellipse', fillcolor='#4285f4', fontcolor='white')
        c.node('firebase', 'Firebase/FCM\n🔄 TODO', shape='ellipse', fillcolor='#ffca28')
    
    # Connections
    dot.edge('server', 'express')
    dot.edge('server', 'socketio')
    
    # Middleware chain
    dot.edge('express', 'helmet')
    dot.edge('helmet', 'cors')
    dot.edge('cors', 'auth_mw')
    dot.edge('auth_mw', 'rateLimit')
    
    # Routes from express
    for route in ['auth_route', 'dispatch_route', 'mobile_driver', 'owner_route', 'admin_route']:
        dot.edge('rateLimit', route, style='dashed')
    
    # Route to service connections
    dot.edge('dispatch_route', 'jobSvc')
    dot.edge('dispatch_route', 'autoDispatch')
    dot.edge('dispatch_zones', 'zoneSvc')
    dot.edge('mobile_driver', 'trackingSvc')
    dot.edge('mobile_driver', 'earningsSvc')
    
    # Socket connections
    dot.edge('socketio', 'driverConnect')
    dot.edge('socketio', 'enhancedHandlers')
    dot.edge('driverConnect', 'locationUpdate')
    dot.edge('locationUpdate', 'trackingSvc')
    dot.edge('enhancedHandlers', 'statusChange')
    
    # Service to service
    dot.edge('autoDispatch', 'queueMgmt')
    dot.edge('autoDispatch', 'zoneSvc')
    dot.edge('jobSvc', 'jobStateMachine')
    dot.edge('jobStateMachine', 'jobAudit')
    dot.edge('pricingSvc', 'fareCalcSvc')
    
    # Services to data
    dot.edge('prisma', 'postgres')
    for svc in ['jobSvc', 'trackingSvc', 'earningsSvc', 'zoneSvc']:
        dot.edge(svc, 'prisma', style='dashed')
    
    # External connections
    dot.edge('stripeSvc', 'stripe')
    dot.edge('routingSvc', 'googleMaps')
    dot.edge('notifSvc', 'firebase', style='dashed', label='TODO')
    
    dot.render(str(OUTPUT_DIR / 'backend_architecture'), cleanup=True)
    print("✓ Backend Server diagram generated")


def create_communication_flow_diagram():
    """Create communication flow between all components"""
    dot = graphviz.Digraph('System Communication', format='png')
    dot.attr(rankdir='LR', splines='polyline', nodesep='1', ranksep='1.5')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='12')
    dot.attr('edge', fontsize='10')
    
    # Title
    dot.node('title', 'SYSTEM COMMUNICATION FLOW', 
             shape='none', fontsize='18', fontcolor='#1f2937')
    
    # Dispatch Panel
    with dot.subgraph(name='cluster_dispatch') as c:
        c.attr(label='DISPATCH PANEL', style='filled', color='#dbeafe', fontsize='14')
        c.node('d_ui', 'UI Components\n(JobBoard, Map)', fillcolor='#93c5fd')
        c.node('d_socket', 'Socket Client', fillcolor='#60a5fa')
        c.node('d_api', 'HTTP Client', fillcolor='#60a5fa')
    
    # Driver App
    with dot.subgraph(name='cluster_driver') as c:
        c.attr(label='DRIVER APP', style='filled', color='#dcfce7', fontsize='14')
        c.node('dr_ui', 'Screens\n(Home, ActiveJob)', fillcolor='#86efac')
        c.node('dr_socket', 'Socket Client', fillcolor='#4ade80')
        c.node('dr_api', 'HTTP Client', fillcolor='#4ade80')
        c.node('dr_gps', 'GPS Service', fillcolor='#22c55e')
    
    # Backend
    with dot.subgraph(name='cluster_backend') as c:
        c.attr(label='BACKEND SERVER', style='filled', color='#ede9fe', fontsize='14')
        c.node('b_rest', 'REST API\n(Express)', fillcolor='#a78bfa')
        c.node('b_socket', 'Socket.IO\nServer', fillcolor='#8b5cf6', fontcolor='white')
        c.node('b_services', 'Services Layer', fillcolor='#7c3aed', fontcolor='white')
        c.node('b_db', 'Database\n(Prisma)', fillcolor='#6d28d9', fontcolor='white')
    
    # External
    c.node('ext_db', 'PostgreSQL', shape='cylinder', fillcolor='#336791', fontcolor='white')
    c.node('ext_maps', 'Google Maps', shape='ellipse', fillcolor='#4285f4', fontcolor='white')
    c.node('ext_stripe', 'Stripe', shape='ellipse', fillcolor='#6772e5', fontcolor='white')
    
    # HTTP Connections
    dot.edge('d_api', 'b_rest', label='HTTP/REST\nJobs, Zones, Drivers', color='#2563eb')
    dot.edge('dr_api', 'b_rest', label='HTTP/REST\nShift, Profile, Jobs', color='#16a34a')
    
    # WebSocket Connections
    dot.edge('d_socket', 'b_socket', label='WebSocket\n• job:created\n• driver:status\n• zone:update', 
             color='#dc2626', style='bold')
    dot.edge('dr_socket', 'b_socket', label='WebSocket\n• location:update\n• job:offer\n• job:status', 
             color='#dc2626', style='bold')
    
    # Internal Backend
    dot.edge('b_rest', 'b_services')
    dot.edge('b_socket', 'b_services')
    dot.edge('b_services', 'b_db')
    dot.edge('b_db', 'ext_db')
    
    # External Services
    dot.edge('b_services', 'ext_maps', style='dashed', label='Geocoding\nDirections')
    dot.edge('b_services', 'ext_stripe', style='dashed', label='Payments')
    
    # GPS Flow
    dot.edge('dr_gps', 'dr_socket', label='Location Data')
    
    # UI updates
    dot.edge('d_socket', 'd_ui', label='Real-time\nupdates', style='dotted')
    dot.edge('dr_socket', 'dr_ui', label='Job offers\nStatus updates', style='dotted')
    
    dot.render(str(OUTPUT_DIR / 'communication_flow'), cleanup=True)
    print("✓ Communication flow diagram generated")


def create_job_flow_diagram():
    """Create job lifecycle flow diagram"""
    dot = graphviz.Digraph('Job Flow', format='png')
    dot.attr(rankdir='LR', nodesep='0.7', ranksep='1')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='11')
    
    # Title
    dot.node('title', 'JOB LIFECYCLE FLOW', shape='none', fontsize='16', fontcolor='#1f2937')
    
    # Status nodes
    dot.node('PENDING', 'PENDING\n(New Job)', fillcolor='#fef3c7')
    dot.node('ASSIGNED', 'ASSIGNED\n(Driver Selected)', fillcolor='#dbeafe')
    dot.node('ACCEPTED', 'ACCEPTED\n(Driver Confirmed)', fillcolor='#dcfce7')
    dot.node('ARRIVED', 'ARRIVED\n(At Pickup)', fillcolor='#d1fae5')
    dot.node('STARTED', 'STARTED\n(In Progress)', fillcolor='#a7f3d0')
    dot.node('COMPLETED', 'COMPLETED\n(At Dropoff)', fillcolor='#6ee7b7')
    dot.node('PAID', 'PAID\n(Payment Done)', fillcolor='#34d399')
    
    # Alternative states
    dot.node('REJECTED', 'REJECTED', fillcolor='#fee2e2')
    dot.node('CANCELLED', 'CANCELLED', fillcolor='#fecaca')
    dot.node('NO_SHOW', 'NO_SHOW', fillcolor='#fca5a5')
    dot.node('PAUSED', 'PAUSED', fillcolor='#e5e7eb')
    
    # Main flow
    dot.edge('PENDING', 'ASSIGNED', label='assign driver')
    dot.edge('ASSIGNED', 'ACCEPTED', label='driver accepts')
    dot.edge('ACCEPTED', 'ARRIVED', label='driver at pickup')
    dot.edge('ARRIVED', 'STARTED', label='passenger in')
    dot.edge('STARTED', 'COMPLETED', label='reached dropoff')
    dot.edge('COMPLETED', 'PAID', label='payment processed')
    
    # Alternative flows
    dot.edge('ASSIGNED', 'REJECTED', label='driver rejects', color='red')
    dot.edge('REJECTED', 'PENDING', label='re-queue', style='dashed')
    dot.edge('PENDING', 'CANCELLED', label='cancelled', color='red')
    dot.edge('ARRIVED', 'NO_SHOW', label='passenger no show', color='orange')
    dot.edge('STARTED', 'PAUSED', label='pause', style='dashed')
    dot.edge('PAUSED', 'STARTED', label='resume', style='dashed')
    
    # Actors
    dot.node('dispatcher', 'Dispatcher', shape='ellipse', fillcolor='#c4b5fd')
    dot.node('driver', 'Driver', shape='ellipse', fillcolor='#86efac')
    dot.node('system', 'System', shape='ellipse', fillcolor='#fcd34d')
    
    dot.edge('dispatcher', 'PENDING', label='creates', style='dotted')
    dot.edge('dispatcher', 'ASSIGNED', label='assigns', style='dotted')
    dot.edge('driver', 'ACCEPTED', label='accepts', style='dotted')
    dot.edge('driver', 'ARRIVED', label='arrives', style='dotted')
    dot.edge('driver', 'STARTED', label='starts', style='dotted')
    dot.edge('driver', 'COMPLETED', label='completes', style='dotted')
    dot.edge('system', 'PAID', label='processes', style='dotted')
    
    dot.render(str(OUTPUT_DIR / 'job_flow'), cleanup=True)
    print("✓ Job lifecycle flow diagram generated")


def create_data_flow_diagram():
    """Create data flow diagram showing key data paths"""
    dot = graphviz.Digraph('Data Flow', format='png')
    dot.attr(rankdir='TB', nodesep='0.8', ranksep='1')
    dot.attr('node', shape='box', style='rounded,filled', fontsize='11')
    
    # Title
    dot.node('title', 'REAL-TIME DATA FLOW', shape='none', fontsize='16', fontcolor='#1f2937')
    
    # Driver Location Flow
    with dot.subgraph(name='cluster_location') as c:
        c.attr(label='1. DRIVER LOCATION FLOW', style='filled', color='#d1fae5')
        c.node('gps', 'GPS Sensor', fillcolor='#6ee7b7')
        c.node('loc_svc', 'LocationService\n(Driver App)', fillcolor='#4ade80')
        c.node('loc_ctx', 'LocationContext', fillcolor='#22c55e')
        c.node('socket_emit', 'Socket Emit\n(location:update)', fillcolor='#16a34a', fontcolor='white')
    
    # Backend Processing
    with dot.subgraph(name='cluster_backend') as c:
        c.attr(label='2. BACKEND PROCESSING', style='filled', color='#ede9fe')
        c.node('socket_recv', 'Socket.IO\nReceive', fillcolor='#a78bfa')
        c.node('tracking', 'TrackingService', fillcolor='#8b5cf6', fontcolor='white')
        c.node('zone_detect', 'ZoneDetection\nService', fillcolor='#7c3aed', fontcolor='white')
        c.node('db_update', 'Database\nUpdate', fillcolor='#6d28d9', fontcolor='white')
    
    # Broadcast to Dispatch
    with dot.subgraph(name='cluster_dispatch') as c:
        c.attr(label='3. DISPATCH UPDATE', style='filled', color='#dbeafe')
        c.node('broadcast', 'Socket Broadcast\n(zone:driver-update)', fillcolor='#60a5fa')
        c.node('dispatch_recv', 'Dispatch Panel\nSocket Receive', fillcolor='#3b82f6', fontcolor='white')
        c.node('map_update', 'Map Marker\nUpdate', fillcolor='#2563eb', fontcolor='white')
    
    # Flow connections
    dot.edge('gps', 'loc_svc', label='coords')
    dot.edge('loc_svc', 'loc_ctx', label='state update')
    dot.edge('loc_ctx', 'socket_emit', label='throttled')
    dot.edge('socket_emit', 'socket_recv', label='WebSocket', color='red', style='bold')
    dot.edge('socket_recv', 'tracking')
    dot.edge('tracking', 'zone_detect')
    dot.edge('zone_detect', 'db_update')
    dot.edge('db_update', 'broadcast')
    dot.edge('broadcast', 'dispatch_recv', label='WebSocket', color='red', style='bold')
    dot.edge('dispatch_recv', 'map_update')
    
    # Timing annotations
    dot.node('time1', '~500ms', shape='none', fontsize='9', fontcolor='gray')
    dot.node('time2', '~100ms', shape='none', fontsize='9', fontcolor='gray')
    dot.node('time3', '~50ms', shape='none', fontsize='9', fontcolor='gray')
    
    dot.render(str(OUTPUT_DIR / 'data_flow'), cleanup=True)
    print("✓ Data flow diagram generated")


def main():
    print("""
╔════════════════════════════════════════════════════════════════════════════════╗
║              TAXITIME DETAILED MODULE DIAGRAM GENERATOR                         ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("Generating detailed diagrams...\n")
    
    create_dispatch_diagram()
    create_driver_app_diagram()
    create_backend_diagram()
    create_communication_flow_diagram()
    create_job_flow_diagram()
    create_data_flow_diagram()
    
    print(f"\n✅ All diagrams generated in: {OUTPUT_DIR}")
    print("\nFiles created:")
    print("  • dispatch_architecture.png")
    print("  • driver_app_architecture.png")
    print("  • backend_architecture.png")
    print("  • communication_flow.png")
    print("  • job_flow.png")
    print("  • data_flow.png")


if __name__ == '__main__':
    main()
