// Theme Manager for NPC RPG Manager

class ThemeManager {
    constructor() {
        this.currentTheme = localStorage.getItem('npc-theme') || 'dark-professional';
        this.init();
    }

    init() {
        // Apply saved theme on load
        this.applyTheme(this.currentTheme);
        
        // Setup theme selector
        const themeSelect = document.getElementById('theme-select');
        if (themeSelect) {
            themeSelect.value = this.currentTheme;
            themeSelect.addEventListener('change', (e) => {
                this.changeTheme(e.target.value);
            });
        }

        // Prevent transition flash on page load
        document.body.classList.add('no-transition');
        setTimeout(() => {
            document.body.classList.remove('no-transition');
        }, 100);
    }

    changeTheme(themeName) {
        // Validate theme name
        const validThemes = [
            'dark-professional',
            'light-professional',
            'nord',
            'high-contrast',
            'monokai',
            'cyberpunk'
        ];

        if (!validThemes.includes(themeName)) {
            console.error(`Invalid theme: ${themeName}`);
            return;
        }

        // Apply theme
        this.applyTheme(themeName);
        
        // Save to localStorage
        localStorage.setItem('npc-theme', themeName);
        this.currentTheme = themeName;

        // Dispatch custom event for other components
        window.dispatchEvent(new CustomEvent('themeChanged', {
            detail: { theme: themeName }
        }));
    }

    applyTheme(themeName) {
        document.body.setAttribute('data-theme', themeName);
        
        // Update meta theme-color for mobile browsers
        this.updateMetaThemeColor(themeName);
    }

    updateMetaThemeColor(themeName) {
        let metaThemeColor = document.querySelector('meta[name="theme-color"]');
        if (!metaThemeColor) {
            metaThemeColor = document.createElement('meta');
            metaThemeColor.name = 'theme-color';
            document.head.appendChild(metaThemeColor);
        }

        // Set appropriate color based on theme
        const themeColors = {
            'dark-professional': '#0a0e1a',
            'light-professional': '#ffffff',
            'nord': '#2e3440',
            'high-contrast': '#000000',
            'monokai': '#272822',
            'cyberpunk': '#0a0e27'
        };

        metaThemeColor.content = themeColors[themeName] || '#0a0e1a';
    }

    // Get current theme
    getCurrentTheme() {
        return this.currentTheme;
    }

    // Check if current theme is dark
    isDarkTheme() {
        const darkThemes = ['dark-professional', 'nord', 'high-contrast', 'monokai', 'cyberpunk'];
        return darkThemes.includes(this.currentTheme);
    }

    // Get theme configuration
    getThemeConfig() {
        const configs = {
            'dark-professional': {
                name: 'Dark Professional',
                isDark: true,
                primaryColor: '#4a9eff',
                description: 'Modern dark theme with blue accents'
            },
            'light-professional': {
                name: 'Light Professional',
                isDark: false,
                primaryColor: '#2563eb',
                description: 'Clean light theme for daytime use'
            },
            'nord': {
                name: 'Nord',
                isDark: true,
                primaryColor: '#88c0d0',
                description: 'Arctic, north-bluish color palette'
            },
            'high-contrast': {
                name: 'High Contrast',
                isDark: true,
                primaryColor: '#ffff00',
                description: 'Maximum contrast for accessibility'
            },
            'monokai': {
                name: 'Monokai',
                isDark: true,
                primaryColor: '#a6e22e',
                description: 'Popular code editor theme'
            },
            'cyberpunk': {
                name: 'Cyberpunk',
                isDark: true,
                primaryColor: '#00fff0',
                description: 'Neon-lit futuristic theme'
            }
        };

        return configs[this.currentTheme] || configs['dark-professional'];
    }
}

// Initialize theme manager when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.themeManager = new ThemeManager();
});

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ThemeManager;
}