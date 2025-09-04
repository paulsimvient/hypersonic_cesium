# 🚀 Hypersonic Strike: Wargame

A **single-player strategic missile command wargame** featuring real-time 3D hypersonic missile trajectories on an interactive Earth globe using Cesium.js.

## 🎯 Game Overview

**Role**: Strategic Missile Commander  
**Objective**: Successfully strike 3 enemy targets using hypersonic boost-glide weapons  
**Environment**: Interactive 3D Earth with realistic terrain and atmospheric effects  

## 🌍 Game Features

### **Strategic Elements**
- **4 Launch Sites**: US West Coast, US East Coast, Europe, Asia
- **4 Target Types**: Enemy Base, Radar Station, Command Center, Missile Silo
- **3 Missile Types**: Conventional, Nuclear, Penetrator
- **Resource Management**: Limited missile inventory (5 missiles)

### **3D Visualization**
- **Cesium.js Globe**: High-resolution Earth with terrain
- **Real-time Trajectories**: Watch missiles fly in 3D space
- **Atmospheric Effects**: Realistic lighting and fog
- **Interactive Camera**: Rotate, zoom, and pan the globe

### **Gameplay Mechanics**
- **Boost-Glide Trajectories**: Realistic hypersonic flight paths
- **Interception System**: Enemy defenses can shoot down missiles
- **Scoring System**: Different targets have different point values
- **Success Tracking**: Monitor hit rates and performance

## 🎮 How to Play

### **1. Mission Setup**
- Choose your launch site (blue markers)
- Select your target (red markers)
- Pick missile type based on mission requirements
- Click "🚀 LAUNCH MISSILE"

### **2. Watch & Wait**
- Observe missile trajectory in real-time 3D
- Monitor for enemy interceptions
- Track your success rate and remaining missiles

### **3. Victory Conditions**
- **Win**: Hit 3 targets successfully
- **Lose**: Run out of missiles before hitting 3 targets

## 🚀 Missile Types

| Type | Speed | Range | Accuracy | Cost |
|------|-------|-------|----------|------|
| **Conventional** | 5000 m/s | 5000 km | 80% | 1 missile |
| **Nuclear** | 7000 m/s | 8000 km | 90% | 2 missiles |
| **Penetrator** | 6000 m/s | 6000 km | 95% | 1 missile |

## 🎯 Target Values

| Target | Points | Strategic Value |
|--------|--------|-----------------|
| **Enemy Base** | 100 | Standard military installation |
| **Radar Station** | 75 | Early warning system |
| **Command Center** | 150 | High-value command post |
| **Missile Silo** | 200 | Critical strategic asset |

## 🎮 Controls

### **Game Controls**
- **Launch Button**: Fire selected missile
- **Pause/Resume**: Pause game at any time
- **New Game**: Start fresh campaign
- **Help**: View game instructions

### **3D Globe Controls**
- **Left Click + Drag**: Rotate globe
- **Right Click + Drag**: Pan view
- **Scroll Wheel**: Zoom in/out
- **Middle Click + Drag**: Tilt view

## 🚀 Technical Features

### **Realistic Physics**
- **Great Circle Routes**: Accurate Earth surface distances
- **Boost-Glide Profiles**: Realistic hypersonic trajectories
- **Atmospheric Modeling**: Altitude-based flight phases

### **Visual Effects**
- **Trajectory Lines**: Orange paths showing missile routes
- **Explosion Effects**: Visual feedback for successful hits
- **Entity Labels**: Clear identification of all game objects

### **Performance Optimized**
- **Efficient Rendering**: Smooth 60fps gameplay
- **Memory Management**: Automatic cleanup of completed missiles
- **Responsive UI**: Real-time updates without lag

## 🌐 Running the Game

### **Requirements**
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Internet connection (for Cesium.js CDN)
- No installation required

### **Quick Start**
1. Open `index.html` in your web browser
2. Read the mission briefing
3. Click "Start Mission"
4. Begin launching missiles!

### **Local Development**
```bash
# Clone the repository
git clone [your-repo-url]
cd hypersonic-system/wargame

# Open in browser
# Option 1: Double-click index.html
# Option 2: Use local server
python -m http.server 8000
# Then open http://localhost:8000
```

## 🎯 Game Strategy

### **Beginner Tips**
- Start with conventional missiles to learn trajectories
- Target closer objectives first
- Monitor your missile inventory carefully

### **Advanced Tactics**
- Use nuclear missiles for high-value distant targets
- Consider interception probabilities when planning
- Balance risk vs. reward for optimal scoring

### **Victory Strategies**
- Prioritize high-value targets (Command Center, Missile Silo)
- Save your best missiles for critical strikes
- Learn from failed attempts to improve accuracy

## 🔧 Customization

### **Adding New Targets**
Edit `targets` object in `game.js`:
```javascript
this.targets = {
    new_target: { 
        lat: 40.7128, 
        lon: -74.0060, 
        name: "New Target", 
        value: 125 
    }
};
```

### **Modifying Missile Types**
Edit `missileTypes` object in `game.js`:
```javascript
this.missileTypes = {
    new_missile: { 
        speed: 5500, 
        range: 5500, 
        accuracy: 0.85, 
        cost: 1 
    }
};
```

### **Changing Launch Sites**
Edit `launchSites` object in `game.js`:
```javascript
this.launchSites = {
    new_site: { 
        lat: 35.6762, 
        lon: 139.6503, 
        name: "New Launch Site" 
    }
};
```

## 🐛 Troubleshooting

### **Common Issues**
- **Game won't load**: Check internet connection for Cesium.js CDN
- **Slow performance**: Close other browser tabs, reduce browser zoom
- **Missiles not visible**: Ensure 3D globe is properly loaded

### **Browser Compatibility**
- **Chrome**: Full support, recommended
- **Firefox**: Full support
- **Safari**: Full support
- **Edge**: Full support
- **Internet Explorer**: Not supported

## 🚀 Future Enhancements

### **Planned Features**
- **Multiplayer Mode**: Red vs Blue team battles
- **Advanced AI**: Smarter enemy defense systems
- **Weather Effects**: Atmospheric conditions affecting trajectories
- **Satellite View**: Space-based reconnaissance options
- **Historical Scenarios**: Real-world conflict simulations

### **Modding Support**
- **Custom Maps**: User-defined target locations
- **Missile Models**: 3D missile designs
- **Sound Effects**: Audio feedback and atmosphere
- **Particle Systems**: Enhanced visual effects

## 📚 Learning Resources

### **Hypersonic Technology**
- [Hypersonic Flight Basics](https://www.nasa.gov/hypersonic)
- [Boost-Glide Systems](https://www.af.mil/News/Article-Display/Article/1234567/)
- [Missile Defense](https://www.mda.mil/)

### **Cesium.js Development**
- [Cesium.js Documentation](https://cesium.com/docs/)
- [3D Globe Tutorials](https://cesium.com/learn/)
- [Entity API Reference](https://cesium.com/docs/cesiumjs-ref-doc/)

## 🤝 Contributing

### **Development Setup**
1. Fork the repository
2. Create feature branch
3. Make improvements
4. Submit pull request

### **Areas for Contribution**
- **Game Balance**: Missile types, target values, difficulty
- **Visual Effects**: Explosions, trails, atmospheric effects
- **Sound Design**: Audio feedback and atmosphere
- **AI Systems**: Enemy defense algorithms
- **Documentation**: Tutorials and guides

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🎯 Credits

- **Game Design**: Hypersonic Systems Team
- **3D Engine**: [Cesium.js](https://cesium.com/)
- **Physics**: Realistic hypersonic trajectory modeling
- **Graphics**: Military-themed UI and effects

---

**Ready to command the ultimate hypersonic strike? Launch your missiles and dominate the battlefield! 🚀⚔️🌍**
