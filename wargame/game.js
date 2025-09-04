// Hypersonic Strike Wargame - Main Game Logic with Python Backend ODE Solver
class HypersonicWargame {
    constructor() {
        this.viewer = null;
        this.gameState = {
            turn: 1,
            score: 0,
            missiles: 5,
            targetsHit: 0,
            missilesLost: 0,
            isPaused: false,
            gameOver: false
        };
        
        this.launchSites = {
            us_west: { lat: 34.0522, lon: -118.2437, name: "US West Coast" },
            us_east: { lat: 40.7128, lon: -74.0060, name: "US East Coast" },
            okinawa: { lat: 26.2124, lon: 127.6809, name: "Okinawa Base" },
            guam: { lat: 13.4443, lon: 144.7937, name: "Guam Base" }
        };
        
        this.targets = {
            taiwan_strait: { lat: 25.0, lon: 120.0, name: "Taiwan Strait", value: 100 },
            coastal_radar: { lat: 23.5, lon: 121.5, name: "Coastal Radar", value: 75 },
            command_center: { lat: 25.0, lon: 121.5, name: "Command Center", value: 150 },
            missile_silo: { lat: 24.5, lon: 120.5, name: "Missile Silo", value: 200 }
        };
        
        this.missileTypes = {
            conventional: { 
                speed: 5000, 
                range: 5000, 
                accuracy: 0.8, 
                cost: 1,
                mass: 1000,      // kg
                diameter: 0.5,    // m
                length: 8.0       // m
            },
            nuclear: { 
                speed: 7000, 
                range: 8000, 
                accuracy: 0.9, 
                cost: 2,
                mass: 1500,      // kg
                diameter: 0.6,    // m
                length: 10.0      // m
            },
            penetrator: { 
                speed: 6000, 
                range: 6000, 
                accuracy: 0.95, 
                cost: 1,
                mass: 1200,      // kg
                diameter: 0.4,    // m
                length: 9.0       // m
            }
        };
        
        this.activeMissiles = [];
        this.gameEntities = [];
        
        // Backend API configuration
        this.backendUrl = 'http://localhost:5000';
        
        this.init();
    }
    
    init() {
        this.initCesium();
        this.initGameUI();
        this.checkBackendHealth();
        this.showMissionBriefing();
        this.setupEventListeners();
    }
    
    async checkBackendHealth() {
        try {
            const response = await fetch(`${this.backendUrl}/health`);
            const health = await response.json();
            
            if (health.rom_available) {
                this.addGameMessage(`✅ Backend connected! Using ${health.method}`, 'success');
            } else {
                this.addGameMessage(`⚠️ Backend connected but ROM not available`, 'warning');
            }
        } catch (error) {
            this.addGameMessage(`❌ Backend not available: ${error.message}`, 'error');
        }
    }
    
    initCesium() {
        try {
            console.log('🚀 Initializing Cesium...');
            
            // Set your Cesium access token
            Cesium.Ion.defaultAccessToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiIyMWJmZDY0MC01ZjZmLTQ5MzEtOTAyZC1kODFjYjhhNTIyMWQiLCJpZCI6MTkwODM4LCJpYXQiOjE3NTY4MzgyOTB9.SE2YHfcvMH_qrh32ZBcTfANIeccRUVaJ50XpjFJ1JI4';
            
            console.log('✅ Token set, creating viewer...');
            
            // Initialize Cesium viewer with simpler configuration first
            this.viewer = new Cesium.Viewer('cesiumContainer', {
                // Use Cesium's default imagery (most reliable)
                baseLayerPicker: false,
                geocoder: false,
                homeButton: false,
                sceneModePicker: false,
                navigationHelpButton: false,
                animation: false,
                timeline: false,
                fullscreenButton: false,
                infoBox: false,
                selectionIndicator: false
            });
            
            console.log('✅ Cesium viewer created successfully');
            
            // Set initial camera position to Taiwan Strait area
            this.viewer.camera.setView({
                destination: Cesium.Cartesian3.fromDegrees(120.0, 25.0, 5000000),
                orientation: {
                    heading: 0.0,
                    pitch: -Cesium.Math.PI_OVER_TWO,
                    roll: 0.0
                }
            });
            
            console.log('✅ Camera positioned');
            
            // Add atmospheric effects
            this.viewer.scene.globe.enableLighting = true;
            this.viewer.scene.fog.enabled = true;
            this.viewer.scene.fog.density = 0.0001;
            
            console.log('✅ Atmospheric effects enabled');
            
            // Add launch sites and targets
            this.addGameEntities();
            
            console.log('✅ Game entities added');
            
        } catch (error) {
            console.error('❌ Cesium initialization failed:', error);
            this.addGameMessage(`❌ Map failed to load: ${error.message}`, 'error');
            
            // Try fallback approach
            this.initCesiumFallback();
        }
        
        // Using Cesium's default imagery
    }
    
    initCesiumFallback() {
        try {
            console.log('🔄 Trying fallback Cesium initialization...');
            
            // Create a minimal viewer
            this.viewer = new Cesium.Viewer('cesiumContainer', {
                imageryProvider: false,
                terrainProvider: false,
                baseLayerPicker: false,
                geocoder: false,
                homeButton: false,
                sceneModePicker: false,
                navigationHelpButton: false,
                animation: false,
                timeline: false,
                fullscreenButton: false,
                infoBox: false,
                selectionIndicator: false
            });
            
            console.log('✅ Fallback viewer created');
            
            // Set camera
            this.viewer.camera.setView({
                destination: Cesium.Cartesian3.fromDegrees(120.0, 25.0, 5000000)
            });
            
            // Add entities
            this.addGameEntities();
            
        } catch (fallbackError) {
            console.error('❌ Fallback also failed:', fallbackError);
            this.addGameMessage('❌ 3D map unavailable - using 2D fallback', 'error');
        }
    }
    
    // Removed tryUpgradeImagery method - using default Cesium imagery
    
    addGameEntities() {
        // Add launch sites
        Object.entries(this.launchSites).forEach(([key, site]) => {
            const entity = this.viewer.entities.add({
                position: Cesium.Cartesian3.fromDegrees(site.lon, site.lat),
                point: {
                    pixelSize: 15,
                    color: Cesium.Color.BLUE,
                    outlineColor: Cesium.Color.WHITE,
                    outlineWidth: 2
                },
                label: {
                    text: site.name,
                    font: '14pt sans-serif',
                    fillColor: Cesium.Color.WHITE,
                    outlineColor: Cesium.Color.BLACK,
                    outlineWidth: 2,
                    style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                    pixelOffset: new Cesium.Cartesian2(0, -30)
                }
            });
            this.gameEntities.push({ type: 'launchSite', key, entity });
        });
        
        // Add targets
        Object.entries(this.targets).forEach(([key, target]) => {
            const entity = this.viewer.entities.add({
                position: Cesium.Cartesian3.fromDegrees(target.lon, target.lat),
                point: {
                    pixelSize: 20,
                    color: Cesium.Color.RED,
                    outlineColor: Cesium.Color.YELLOW,
                    outlineWidth: 3
                },
                label: {
                    text: target.name,
                    font: '14pt sans-serif',
                    fillColor: Cesium.Color.YELLOW,
                    outlineColor: Cesium.Color.BLACK,
                    outlineWidth: 2,
                    style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                    pixelOffset: new Cesium.Cartesian2(0, -35)
                }
            });
            this.gameEntities.push({ type: 'target', key, entity });
        });
    }
    
    initGameUI() {
        this.updateGameStats();
        this.updateBattleStatus();
    }
    
    setupEventListeners() {
        // Launch button
        document.getElementById('launchButton').addEventListener('click', () => {
            this.launchMissile();
        });
        
        // Game control buttons
        document.getElementById('newGameBtn').addEventListener('click', () => {
            this.newGame();
        });
        
        document.getElementById('pauseBtn').addEventListener('click', () => {
            this.togglePause();
        });
        
        document.getElementById('helpBtn').addEventListener('click', () => {
            this.showHelp();
        });
        
        // Matplotlib graphs button
        document.getElementById('graphsBtn').addEventListener('click', () => {
            this.openMatplotlibGraphs();
        });
        
        // Mission briefing
        document.getElementById('startMissionBtn').addEventListener('click', () => {
            this.startMission();
        });
        
        // Game over
        document.getElementById('playAgainBtn').addEventListener('click', () => {
            this.newGame();
        });
    }
    
    showMissionBriefing() {
        document.getElementById('missionModal').style.display = 'block';
    }
    
    startMission() {
        document.getElementById('missionModal').style.display = 'none';
        this.addGameMessage('Mission started! Choose your targets and launch missiles.', 'success');
    }
    
    launchMissile() {
        if (this.gameState.missiles <= 0) {
            this.addGameMessage('No missiles remaining!', 'error');
            return;
        }
        
        const launchSite = document.getElementById('launchSite').value;
        const targetSite = document.getElementById('targetSite').value;
        const missileType = document.getElementById('missileType').value;
        
        if (!launchSite || !targetSite || !missileType) {
            this.addGameMessage('Please select all options before launching.', 'warning');
            return;
        }
        
        // Deduct missile
        this.gameState.missiles--;
        this.updateGameStats();
        
        // Launch missile
        this.fireMissile(launchSite, targetSite, missileType);
        
                 const launchSiteName = this.launchSites[launchSite]?.name || 'Unknown Launch Site';
         const targetSiteName = this.targets[targetSite]?.name || 'Unknown Target';
         this.addGameMessage(`Missile launched from ${launchSiteName} to ${targetSiteName}!`, 'success');
    }
    
    async fireMissile(launchSiteKey, targetKey, missileTypeKey) {
        const launchSite = this.launchSites[launchSiteKey];
        const target = this.targets[targetKey];
        const missileType = this.missileTypes[missileTypeKey];
        
        // Show loading message
        this.addGameMessage('🔄 Calculating trajectory with Python ODE solver...', 'info');
        
        try {
                         // Call Python backend for trajectory calculation
             const trajectory = await this.calculateTrajectoryFromBackend(launchSite, target, missileTypeKey);
             
             // Debug: Log the trajectory response
             console.log('🚀 Backend trajectory response:', trajectory);
             
             if (!trajectory.success) {
                 this.addGameMessage(`❌ Trajectory calculation failed: ${trajectory.error}`, 'error');
                 // Refund the missile
                 this.gameState.missiles++;
                 this.updateGameStats();
                 return;
             }
            
                         // Create missile entity
             const missile = this.viewer.entities.add({
                 position: Cesium.Cartesian3.fromDegrees(
                     trajectory.positions[0].lon || trajectory.positions[0][0], 
                     trajectory.positions[0].lat || trajectory.positions[0][1], 
                     trajectory.positions[0].alt || trajectory.positions[0][2]
                 ),
                model: {
                    uri: 'https://raw.githubusercontent.com/AnalyticalGraphicsInc/cesium/master/Apps/SampleData/models/CesiumAir/Cesium_Air.glb',
                    minimumPixelSize: 64,
                    maximumScale: 20000
                },
                label: {
                    text: `${missileTypeKey.toUpperCase()} Missile\nCalculating...`,
                    font: '12pt sans-serif',
                    fillColor: Cesium.Color.YELLOW,
                    outlineColor: Cesium.Color.BLACK,
                    outlineWidth: 2,
                    style: Cesium.LabelStyle.FILL_AND_OUTLINE,
                    pixelOffset: new Cesium.Cartesian2(0, -20)
                }
            });
            
                         // Convert positions to Cesium format
             const cesiumPositions = trajectory.positions.map(pos => {
                 const lon = pos.lon || pos[0];
                 const lat = pos.lat || pos[1];
                 const alt = pos.alt || pos[2];
                 return Cesium.Cartesian3.fromDegrees(lon, lat, alt);
             });
            
            // Add trajectory line
            const trajectoryLine = this.viewer.entities.add({
                polyline: {
                    positions: cesiumPositions,
                    width: 3,
                    material: Cesium.Color.ORANGE,
                    clampToGround: false
                }
            });
            
            // Animate missile
            const missileData = {
                entity: missile,
                trajectory: trajectoryLine,
                positions: cesiumPositions,
                currentIndex: 0,
                target: target,
                missileType: missileType,
                launchSite: launchSite,
                trajectoryData: trajectory
            };
            
            this.activeMissiles.push(missileData);
            this.animateMissile(missileData);
            
                    this.addGameMessage(`✅ Trajectory calculated using ${trajectory.method}`, 'success');
        
        // Send data to matplotlib graphs if available
        if (window.trajectoryGraphs) {
            window.trajectoryGraphs.add_trajectory_data(trajectory);
        }
        
    } catch (error) {
        this.addGameMessage(`❌ Backend error: ${error.message}`, 'error');
        // Refund the missile
        this.gameState.missiles++;
        this.updateGameStats();
    }
    }
    
    async calculateTrajectoryFromBackend(launchSite, target, missileType) {
        const response = await fetch(`${this.backendUrl}/calculate_trajectory`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                launch_site: launchSite,
                target: target,
                missile_type: missileType
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        return await response.json();
    }
    
    animateMissile(missileData) {
        const animate = () => {
            if (missileData.currentIndex >= missileData.positions.length - 1) {
                // Missile reached target
                this.missileHit(missileData);
                return;
            }
            
            // Move missile to next position
            missileData.currentIndex++;
            missileData.entity.position = missileData.positions[missileData.currentIndex];
            
                                      // Update missile label with real-time data from Python solver
             const idx = missileData.currentIndex;
             const altitude = missileData.trajectoryData.altitudes?.[idx] || missileData.positions[idx].alt || 0;
             const velocity = missileData.trajectoryData.velocities?.[idx] || 1000;
             const mach = missileData.trajectoryData.mach_numbers?.[idx] || 1.0;
             const dynamicPressure = missileData.trajectoryData.dynamic_pressures?.[idx] || 100000;
             const dragForce = missileData.trajectoryData.drag_forces?.[idx] || 10000;
             const gLoading = missileData.trajectoryData.g_loadings?.[idx] || 1.0;
             
             missileData.entity.label.text = 
                 `${missileData.missileType.name?.toUpperCase() || 'MISSILE'}\n` +
                 `Alt: ${(altitude/1000).toFixed(1)}km\n` +
                 `Mach: ${mach.toFixed(1)}\n` +
                 `G: ${gLoading.toFixed(1)}`;
            
            // Check for interception (based on dynamic pressure and altitude)
            let interceptionChance = 0.01; // Base 1% chance
            
            // Higher chance at lower altitudes (easier to intercept)
            if (altitude < 20000) { // Below 20km
                interceptionChance = 0.03;
            }
            if (altitude < 10000) { // Below 10km
                interceptionChance = 0.05;
            }
            
            // Higher chance at higher dynamic pressures (more visible)
            if (dynamicPressure > 100) { // High dynamic pressure
                interceptionChance *= 1.5;
            }
            
            if (Math.random() < interceptionChance) {
                this.missileIntercepted(missileData);
                return;
            }
            
            // Continue animation
            requestAnimationFrame(animate);
        };
        
        animate();
    }
    
    missileHit(missileData) {
        // Remove missile and trajectory
        this.viewer.entities.remove(missileData.entity);
        this.viewer.entities.remove(missileData.trajectory);
        
        // Remove from active missiles
        const index = this.activeMissiles.indexOf(missileData);
        if (index > -1) {
            this.activeMissiles.splice(index, 1);
        }
        
                 // Update game state
         this.gameState.targetsHit++;
         this.gameState.score += missileData.target?.value || 100;
        
                 // Show explosion effect
         this.showExplosion(missileData.target);
         
         // Update UI
         this.updateGameStats();
         this.updateBattleStatus();
         
         // Check win condition
         if (this.gameState.targetsHit >= 3) {
             this.gameWon();
         }
         
         const targetName = missileData.target?.name || 'Unknown Target';
         const targetValue = missileData.target?.value || 100;
         this.addGameMessage(`Target ${targetName} destroyed! +${targetValue} points`, 'success');
    }
    
    missileIntercepted(missileData) {
        // Remove missile and trajectory
        this.viewer.entities.remove(missileData.entity);
        this.viewer.entities.remove(missileData.trajectory);
        
        // Remove from active missiles
        const index = this.activeMissiles.indexOf(missileData);
        if (index > -1) {
            this.activeMissiles.splice(index, 1);
        }
        
        // Update game state
        this.gameState.missilesLost++;
        
        // Update UI
        this.updateGameStats();
        this.updateBattleStatus();
        
                 const targetName = missileData.target?.name || 'Unknown Target';
         this.addGameMessage(`Missile intercepted! Target ${targetName} defended.`, 'warning');
    }
    
         showExplosion(target) {
         // Create explosion effect
         const explosion = this.viewer.entities.add({
             position: Cesium.Cartesian3.fromDegrees(target?.lon || 0, target?.lat || 0, 0),
            point: {
                pixelSize: 50,
                color: Cesium.Color.ORANGE,
                outlineColor: Cesium.Color.RED,
                outlineWidth: 5
            }
        });
        
        // Remove explosion after delay
        setTimeout(() => {
            this.viewer.entities.remove(explosion);
        }, 2000);
    }
    
    addGameMessage(message, type = 'info') {
        const messageDiv = document.createElement('div');
        messageDiv.className = `gameMessage ${type}`;
        messageDiv.textContent = message;
        
        const messagesContainer = document.getElementById('gameMessages');
        messagesContainer.appendChild(messageDiv);
        
        // Remove message after 5 seconds
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.parentNode.removeChild(messageDiv);
            }
        }, 5000);
    }
    
    updateGameStats() {
        document.getElementById('turnCounter').textContent = `Turn: ${this.gameState.turn}`;
        document.getElementById('score').textContent = `Score: ${this.gameState.score}`;
        document.getElementById('missiles').textContent = `Missiles: ${this.gameState.missiles}`;
    }
    
    updateBattleStatus() {
        document.getElementById('targetsHit').textContent = this.gameState.targetsHit;
        document.getElementById('missilesLost').textContent = this.gameState.missilesLost;
        
        const totalLaunched = this.gameState.targetsHit + this.gameState.missilesLost;
        const successRate = totalLaunched > 0 ? Math.round((this.gameState.targetsHit / totalLaunched) * 100) : 0;
        document.getElementById('successRate').textContent = `${successRate}%`;
    }
    
    togglePause() {
        this.gameState.isPaused = !this.gameState.isPaused;
        const pauseBtn = document.getElementById('pauseBtn');
        
        if (this.gameState.isPaused) {
            pauseBtn.textContent = '▶️ Resume';
            this.addGameMessage('Game paused', 'warning');
        } else {
            pauseBtn.textContent = '⏸️ Pause';
            this.addGameMessage('Game resumed', 'success');
        }
    }
    
    newGame() {
        // Reset game state
        this.gameState = {
            turn: 1,
            score: 0,
            missiles: 5,
            targetsHit: 0,
            missilesLost: 0,
            isPaused: false,
            gameOver: false
        };
        
        // Clear active missiles
        this.activeMissiles.forEach(missile => {
            this.viewer.entities.remove(missile.entity);
            this.viewer.entities.remove(missile.trajectory);
        });
        this.activeMissiles = [];
        
        // Hide game over modal
        document.getElementById('gameOverModal').style.display = 'none';
        
        // Update UI
        this.updateGameStats();
        this.updateBattleStatus();
        
        this.addGameMessage('New game started!', 'success');
    }
    
    gameWon() {
        this.gameState.gameOver = true;
        
        document.getElementById('gameOverTitle').textContent = '🎉 Mission Accomplished!';
        document.getElementById('gameOverStats').innerHTML = `
            <p>Final Score: ${this.gameState.score}</p>
            <p>Targets Hit: ${this.gameState.targetsHit}</p>
            <p>Missiles Lost: ${this.gameState.missilesLost}</p>
            <p>Success Rate: ${Math.round((this.gameState.targetsHit / (this.gameState.targetsHit + this.gameState.missilesLost)) * 100)}%</p>
        `;
        
        document.getElementById('gameOverModal').style.display = 'block';
        this.addGameMessage('Congratulations! You have successfully completed the mission!', 'success');
    }
    
    openMatplotlibGraphs() {
        // Open matplotlib graphs in a new window
        try {
            // Create a new window for the graphs
            const graphsWindow = window.open('', 'TrajectoryGraphs', 
                'width=1200,height=800,scrollbars=yes,resizable=yes');
            
            if (graphsWindow) {
                // Write HTML content with embedded matplotlib
                graphsWindow.document.write(`
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <title>Hypersonic Trajectory Analysis</title>
                        <style>
                            body { font-family: Arial, sans-serif; margin: 20px; }
                            .header { text-align: center; margin-bottom: 20px; }
                            .graphs-container { display: flex; flex-wrap: wrap; justify-content: center; }
                            .graph { margin: 10px; border: 1px solid #ccc; padding: 10px; }
                            .controls { text-align: center; margin: 20px; }
                            button { padding: 10px 20px; margin: 5px; font-size: 14px; }
                        </style>
                    </head>
                    <body>
                        <div class="header">
                            <h1>🚀 Hypersonic Trajectory Analysis</h1>
                            <p>Real-Time Data from Python ODE Solver</p>
                        </div>
                        
                        <div class="graphs-container">
                            <div class="graph">
                                <h3>Altitude vs Time</h3>
                                <canvas id="altitudeChart" width="400" height="300"></canvas>
                            </div>
                            <div class="graph">
                                <h3>Velocity vs Time</h3>
                                <canvas id="velocityChart" width="400" height="300"></canvas>
                            </div>
                            <div class="graph">
                                <h3>Mach Number vs Time</h3>
                                <canvas id="machChart" width="400" height="300"></canvas>
                            </div>
                            <div class="graph">
                                <h3>Dynamic Pressure vs Time</h3>
                                <canvas id="dpChart" width="400" height="300"></canvas>
                            </div>
                            <div class="graph">
                                <h3>Drag Force vs Time</h3>
                                <canvas id="dragChart" width="400" height="300"></canvas>
                            </div>
                            <div class="graph">
                                <h3>G-Loading vs Time</h3>
                                <canvas id="gChart" width="400" height="300"></canvas>
                            </div>
                        </div>
                        
                        <div class="controls">
                            <button onclick="clearGraphs()">Clear Graphs</button>
                            <button onclick="exportData()">Export Data</button>
                            <div id="status">Status: Waiting for trajectory data...</div>
                        </div>
                        
                        <script>
                            // Simple canvas-based plotting for trajectory data
                            let trajectoryData = {
                                time: [], altitude: [], velocity: [], mach: [],
                                dynamic_pressure: [], drag_force: [], g_loading: []
                            };
                            
                            function drawChart(canvasId, data, title, yLabel, color) {
                                const canvas = document.getElementById(canvasId);
                                const ctx = canvas.getContext('2d');
                                const width = canvas.width;
                                const height = canvas.height;
                                
                                // Clear canvas
                                ctx.clearRect(0, 0, width, height);
                                
                                if (data.length === 0) return;
                                
                                // Draw axes
                                ctx.strokeStyle = '#333';
                                ctx.lineWidth = 2;
                                ctx.beginPath();
                                ctx.moveTo(50, 50);
                                ctx.lineTo(50, height - 50);
                                ctx.lineTo(width - 50, height - 50);
                                ctx.stroke();
                                
                                // Draw title and labels
                                ctx.fillStyle = '#333';
                                ctx.font = '14px Arial';
                                ctx.textAlign = 'center';
                                ctx.fillText(title, width/2, 30);
                                ctx.fillText('Time (s)', width/2, height - 20);
                                ctx.save();
                                ctx.translate(20, height/2);
                                ctx.rotate(-Math.PI/2);
                                ctx.fillText(yLabel, 0, 0);
                                ctx.restore();
                                
                                // Draw data line
                                if (data.length > 1) {
                                    ctx.strokeStyle = color;
                                    ctx.lineWidth = 3;
                                    ctx.beginPath();
                                    
                                    const maxTime = Math.max(...trajectoryData.time);
                                    const maxValue = Math.max(...data);
                                    
                                    for (let i = 0; i < data.length; i++) {
                                        const x = 50 + (trajectoryData.time[i] / maxTime) * (width - 100);
                                        const y = height - 50 - (data[i] / maxValue) * (height - 100);
                                        
                                        if (i === 0) {
                                            ctx.moveTo(x, y);
                                        } else {
                                            ctx.lineTo(x, y);
                                        }
                                    }
                                    ctx.stroke();
                                }
                            }
                            
                            function updateGraphs() {
                                drawChart('altitudeChart', trajectoryData.altitude.map(alt => alt/1000), 
                                        'Altitude vs Time', 'Altitude (km)', '#0066cc');
                                drawChart('velocityChart', trajectoryData.velocity, 
                                        'Velocity vs Time', 'Velocity (m/s)', '#cc0000');
                                drawChart('machChart', trajectoryData.mach, 
                                        'Mach Number vs Time', 'Mach Number', '#00cc00');
                                drawChart('dpChart', trajectoryData.dynamic_pressure.map(dp => dp/1000), 
                                        'Dynamic Pressure vs Time', 'Dynamic Pressure (kPa)', '#ff6600');
                                drawChart('dragChart', trajectoryData.drag_force.map(drag => drag/1000), 
                                        'Drag Force vs Time', 'Drag Force (kN)', '#6600cc');
                                drawChart('gChart', trajectoryData.g_loading, 
                                        'G-Loading vs Time', 'G-Loading (g)', '#cc6600');
                            }
                            
                            function addTrajectoryData(data) {
                                try {
                                    const positions = data.positions || [];
                                    const velocities = data.velocities || [];
                                    const mach_numbers = data.mach_numbers || [];
                                    const dynamic_pressures = data.dynamic_pressures || [];
                                    const drag_forces = data.drag_forces || [];
                                    const g_loadings = data.g_loadings || [];
                                    const altitudes = data.altitudes || [];
                                    
                                    if (positions.length > 0) {
                                        const time_steps = positions.length;
                                        const time_array = Array.from({length: time_steps}, (_, i) => i * 1200 / time_steps);
                                        
                                        trajectoryData.time = time_array;
                                        trajectoryData.altitude = altitudes.length > 0 ? altitudes : positions.map(pos => pos[2]);
                                        trajectoryData.velocity = velocities.length > 0 ? velocities : [1000] * time_steps;
                                        trajectoryData.mach = mach_numbers.length > 0 ? mach_numbers : [1.0] * time_steps;
                                        trajectoryData.dynamic_pressure = dynamic_pressures.length > 0 ? dynamic_pressures : [100000] * time_steps;
                                        trajectoryData.drag_force = drag_forces.length > 0 ? drag_forces : [10000] * time_steps;
                                        trajectoryData.g_loading = g_loadings.length > 0 ? g_loadings : [1.0] * time_steps;
                                        
                                        document.getElementById('status').textContent = 
                                            \`Status: Trajectory data loaded (\${time_steps} points)\`;
                                        
                                        updateGraphs();
                                    }
                                } catch (error) {
                                    console.error('Error adding trajectory data:', error);
                                    document.getElementById('status').textContent = 
                                        \`Status: Error loading data - \${error.message}\`;
                                }
                            }
                            
                            function clearGraphs() {
                                trajectoryData = {time: [], altitude: [], velocity: [], mach: [], 
                                                dynamic_pressure: [], drag_force: [], g_loading: []};
                                updateGraphs();
                                document.getElementById('status').textContent = 'Status: Graphs cleared';
                            }
                            
                            function exportData() {
                                if (trajectoryData.time.length === 0) return;
                                
                                const dataStr = JSON.stringify(trajectoryData, null, 2);
                                const dataBlob = new Blob([dataStr], {type: 'application/json'});
                                const url = URL.createObjectURL(dataBlob);
                                
                                const link = document.createElement('a');
                                link.href = url;
                                link.download = \`trajectory_data_\${new Date().toISOString().slice(0,19).replace(/:/g, '-')}.json\`;
                                link.click();
                                
                                URL.revokeObjectURL(url);
                                document.getElementById('status').textContent = 'Status: Data exported';
                            }
                            
                            // Make addTrajectoryData available globally
                            window.addTrajectoryData = addTrajectoryData;
                        </script>
                    </body>
                    </html>
                `);
                graphsWindow.document.close();
                
                // Store reference to the graphs window
                this.graphsWindow = graphsWindow;
                
                this.addGameMessage('✅ Matplotlib graphs opened in new window', 'success');
            } else {
                this.addGameMessage('❌ Failed to open graphs window (popup blocked?)', 'error');
            }
        } catch (error) {
            this.addGameMessage(`❌ Error opening graphs: ${error.message}`, 'error');
        }
    }
    
    showHelp() {
        alert(`Hypersonic Strike Wargame Help:

🎯 OBJECTIVE: Hit 3 targets to win

🚀 GAMEPLAY:
- Select launch site, target, and missile type
- Click LAUNCH MISSILE to fire
- Watch missiles fly in real-time 3D with PYTHON ODE SOLVER
- Manage your missile inventory (5 missiles)

🎮 CONTROLS:
- Use mouse to rotate, zoom, and pan the 3D globe
- Pause/Resume game as needed
- Monitor battle status and success rate

💡 STRATEGY:
- Choose targets wisely
- Consider missile types and their properties
- Watch for enemy defenses (interceptions)
- Real-time physics: altitude, Mach number, G-loading, drag forces

🚀 PYTHON BACKEND PHYSICS:
- Uses scipy.integrate.solve_ivp ODE solver
- HypersonicMissileROM system equations
- Real atmospheric modeling
- Accurate boost-glide trajectories
- Dynamic pressure calculations
- Aerodynamic coefficients

Good luck, Commander!`);
    }
}

// Initialize game when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.hypersonicGame = new HypersonicWargame();
});
