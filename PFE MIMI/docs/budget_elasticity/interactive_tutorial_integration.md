# 🎓 Interactive Tutorial Integration Guide

## Overview

This guide explains how to integrate interactive tutorials and guided tours into the Budget Elasticity Analysis web application to help new users learn the system effectively.

---

## 🚀 Tutorial System Architecture

### Tutorial Components
```
Interactive Tutorial System
├── Tutorial Engine (JavaScript)
├── Step Definitions (JSON)
├── UI Overlay Components (CSS/HTML)
├── Progress Tracking (LocalStorage)
└── Help Integration (Context-sensitive)
```

### Tutorial Flow
```
User Login → Welcome Check → Tutorial Offer → Step-by-Step Guide → Completion Tracking
```

---

## 📋 Tutorial Implementation

### 1. Tutorial Engine JavaScript

Add to `static/js/budget_elasticity.js`:

```javascript
// Tutorial System Implementation
class BudgetElasticityTutorial {
    constructor() {
        this.currentStep = 0;
        this.totalSteps = 0;
        this.isActive = false;
        this.tutorialData = null;
        this.overlay = null;
        this.init();
    }

    init() {
        this.createTutorialOverlay();
        this.loadTutorialData();
        this.checkFirstVisit();
    }

    createTutorialOverlay() {
        // Create tutorial overlay HTML
        const overlayHTML = `
            <div id="tutorial-overlay" class="tutorial-overlay hidden">
                <div class="tutorial-backdrop"></div>
                <div class="tutorial-popup">
                    <div class="tutorial-header">
                        <h3 id="tutorial-title">Welcome to Budget Elasticity Analysis</h3>
                        <button id="tutorial-close" class="tutorial-close">&times;</button>
                    </div>
                    <div class="tutorial-content">
                        <div id="tutorial-text">Let's get you started with a quick tour!</div>
                        <div class="tutorial-media" id="tutorial-media"></div>
                    </div>
                    <div class="tutorial-footer">
                        <div class="tutorial-progress">
                            <span id="tutorial-step-counter">Step 1 of 8</span>
                            <div class="progress-bar">
                                <div id="tutorial-progress-fill" class="progress-fill"></div>
                            </div>
                        </div>
                        <div class="tutorial-buttons">
                            <button id="tutorial-skip" class="btn btn-secondary">Skip Tour</button>
                            <button id="tutorial-prev" class="btn btn-outline">Previous</button>
                            <button id="tutorial-next" class="btn btn-primary">Next</button>
                        </div>
                    </div>
                </div>
                <div class="tutorial-highlight" id="tutorial-highlight"></div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', overlayHTML);
        this.overlay = document.getElementById('tutorial-overlay');
        this.bindEvents();
    }

    loadTutorialData() {
        // Tutorial steps definition
        this.tutorialData = {
            "welcome": {
                "title": "Welcome to Budget Elasticity Analysis",
                "steps": [
                    {
                        "id": "welcome",
                        "title": "Welcome to MIMI Budget Elasticity",
                        "content": "This powerful tool helps you optimize marketing budgets and predict campaign performance. Let's take a quick tour!",
                        "target": null,
                        "position": "center",
                        "media": {
                            "type": "image",
                            "src": "/static/images/tutorial/welcome.png"
                        }
                    },
                    {
                        "id": "control-panel",
                        "title": "Campaign Control Panel",
                        "content": "Start here by setting your campaign parameters. Choose your target city, sector, bank, and campaign type.",
                        "target": ".control-panel",
                        "position": "right",
                        "highlight": true,
                        "action": "highlight"
                    },
                    {
                        "id": "budget-slider",
                        "title": "Budget Allocation",
                        "content": "Use this slider to set your campaign budget. Watch how the predictions change in real-time as you adjust the amount.",
                        "target": "#budget-slider",
                        "position": "top",
                        "highlight": true,
                        "action": "demo",
                        "demo": {
                            "type": "slider",
                            "values": [5000, 10000, 15000, 10000]
                        }
                    },
                    {
                        "id": "predict-button",
                        "title": "Generate Predictions",
                        "content": "Click this button to generate predictions based on your parameters. The AI models will analyze your inputs and provide forecasts.",
                        "target": "#predict-btn",
                        "position": "top",
                        "highlight": true,
                        "action": "pulse"
                    },
                    {
                        "id": "kpi-cards",
                        "title": "Key Performance Indicators",
                        "content": "These cards show your predicted results: Response Rate, Revenue, ROI, and Confidence Score. Higher confidence means more reliable predictions.",
                        "target": ".kpi-grid",
                        "position": "left",
                        "highlight": true
                    },
                    {
                        "id": "charts-section",
                        "title": "Interactive Charts",
                        "content": "Visualize your data with interactive charts. Hover over data points for details, and use the controls to customize views.",
                        "target": ".charts-container",
                        "position": "top",
                        "highlight": true
                    },
                    {
                        "id": "scenario-builder",
                        "title": "Scenario Builder",
                        "content": "Create and compare multiple scenarios. Save your favorites and analyze different campaign strategies side-by-side.",
                        "target": ".scenario-builder",
                        "position": "left",
                        "highlight": true
                    },
                    {
                        "id": "completion",
                        "title": "You're All Set!",
                        "content": "Great! You now know the basics. Try creating your first prediction, and remember you can access help anytime by clicking the '?' icon.",
                        "target": null,
                        "position": "center",
                        "media": {
                            "type": "image",
                            "src": "/static/images/tutorial/completion.png"
                        }
                    }
                ]
            }
        };
        
        this.totalSteps = this.tutorialData.welcome.steps.length;
    }

    checkFirstVisit() {
        const hasSeenTutorial = localStorage.getItem('budget_elasticity_tutorial_completed');
        const userPreference = localStorage.getItem('tutorial_preference');
        
        if (!hasSeenTutorial && userPreference !== 'skip') {
            setTimeout(() => this.startTutorial(), 1000);
        }
    }

    startTutorial() {
        this.isActive = true;
        this.currentStep = 0;
        this.showStep(0);
        this.overlay.classList.remove('hidden');
        document.body.classList.add('tutorial-active');
        
        // Track tutorial start
        this.trackEvent('tutorial_started');
    }

    showStep(stepIndex) {
        if (stepIndex < 0 || stepIndex >= this.totalSteps) return;
        
        const step = this.tutorialData.welcome.steps[stepIndex];
        this.currentStep = stepIndex;
        
        // Update content
        document.getElementById('tutorial-title').textContent = step.title;
        document.getElementById('tutorial-text').textContent = step.content;
        document.getElementById('tutorial-step-counter').textContent = `Step ${stepIndex + 1} of ${this.totalSteps}`;
        
        // Update progress bar
        const progress = ((stepIndex + 1) / this.totalSteps) * 100;
        document.getElementById('tutorial-progress-fill').style.width = `${progress}%`;
        
        // Handle media
        this.showMedia(step.media);
        
        // Handle highlighting
        this.highlightElement(step.target, step.highlight);
        
        // Handle positioning
        this.positionPopup(step.target, step.position);
        
        // Handle special actions
        this.executeAction(step.action, step);
        
        // Update button states
        this.updateButtons();
    }

    showMedia(media) {
        const mediaContainer = document.getElementById('tutorial-media');
        mediaContainer.innerHTML = '';
        
        if (media) {
            if (media.type === 'image') {
                mediaContainer.innerHTML = `<img src="${media.src}" alt="Tutorial illustration" class="tutorial-image">`;
            } else if (media.type === 'video') {
                mediaContainer.innerHTML = `<video src="${media.src}" controls class="tutorial-video"></video>`;
            }
        }
    }

    highlightElement(target, shouldHighlight) {
        // Remove previous highlights
        document.querySelectorAll('.tutorial-highlighted').forEach(el => {
            el.classList.remove('tutorial-highlighted');
        });
        
        const highlight = document.getElementById('tutorial-highlight');
        
        if (target && shouldHighlight) {
            const element = document.querySelector(target);
            if (element) {
                element.classList.add('tutorial-highlighted');
                
                // Position highlight overlay
                const rect = element.getBoundingClientRect();
                highlight.style.display = 'block';
                highlight.style.top = `${rect.top - 10}px`;
                highlight.style.left = `${rect.left - 10}px`;
                highlight.style.width = `${rect.width + 20}px`;
                highlight.style.height = `${rect.height + 20}px`;
            }
        } else {
            highlight.style.display = 'none';
        }
    }

    positionPopup(target, position) {
        const popup = document.querySelector('.tutorial-popup');
        
        if (!target || position === 'center') {
            // Center the popup
            popup.style.position = 'fixed';
            popup.style.top = '50%';
            popup.style.left = '50%';
            popup.style.transform = 'translate(-50%, -50%)';
            return;
        }
        
        const element = document.querySelector(target);
        if (!element) return;
        
        const rect = element.getBoundingClientRect();
        const popupRect = popup.getBoundingClientRect();
        
        popup.style.position = 'fixed';
        popup.style.transform = 'none';
        
        switch (position) {
            case 'top':
                popup.style.top = `${rect.top - popupRect.height - 20}px`;
                popup.style.left = `${rect.left + (rect.width - popupRect.width) / 2}px`;
                break;
            case 'bottom':
                popup.style.top = `${rect.bottom + 20}px`;
                popup.style.left = `${rect.left + (rect.width - popupRect.width) / 2}px`;
                break;
            case 'left':
                popup.style.top = `${rect.top + (rect.height - popupRect.height) / 2}px`;
                popup.style.left = `${rect.left - popupRect.width - 20}px`;
                break;
            case 'right':
                popup.style.top = `${rect.top + (rect.height - popupRect.height) / 2}px`;
                popup.style.left = `${rect.right + 20}px`;
                break;
        }
        
        // Ensure popup stays within viewport
        this.constrainToViewport(popup);
    }

    constrainToViewport(popup) {
        const rect = popup.getBoundingClientRect();
        const viewport = {
            width: window.innerWidth,
            height: window.innerHeight
        };
        
        if (rect.right > viewport.width) {
            popup.style.left = `${viewport.width - rect.width - 20}px`;
        }
        if (rect.left < 0) {
            popup.style.left = '20px';
        }
        if (rect.bottom > viewport.height) {
            popup.style.top = `${viewport.height - rect.height - 20}px`;
        }
        if (rect.top < 0) {
            popup.style.top = '20px';
        }
    }

    executeAction(action, step) {
        if (!action) return;
        
        switch (action) {
            case 'highlight':
                // Already handled in highlightElement
                break;
            case 'pulse':
                const element = document.querySelector(step.target);
                if (element) {
                    element.classList.add('tutorial-pulse');
                    setTimeout(() => element.classList.remove('tutorial-pulse'), 2000);
                }
                break;
            case 'demo':
                this.runDemo(step.demo, step.target);
                break;
        }
    }

    runDemo(demo, target) {
        if (demo.type === 'slider' && target === '#budget-slider') {
            const slider = document.querySelector(target);
            if (slider && demo.values) {
                let index = 0;
                const interval = setInterval(() => {
                    if (index < demo.values.length) {
                        slider.value = demo.values[index];
                        slider.dispatchEvent(new Event('input'));
                        index++;
                    } else {
                        clearInterval(interval);
                    }
                }, 1000);
            }
        }
    }

    updateButtons() {
        const prevBtn = document.getElementById('tutorial-prev');
        const nextBtn = document.getElementById('tutorial-next');
        
        prevBtn.disabled = this.currentStep === 0;
        
        if (this.currentStep === this.totalSteps - 1) {
            nextBtn.textContent = 'Finish';
            nextBtn.classList.add('btn-success');
        } else {
            nextBtn.textContent = 'Next';
            nextBtn.classList.remove('btn-success');
        }
    }

    bindEvents() {
        // Next button
        document.getElementById('tutorial-next').addEventListener('click', () => {
            if (this.currentStep === this.totalSteps - 1) {
                this.completeTutorial();
            } else {
                this.nextStep();
            }
        });
        
        // Previous button
        document.getElementById('tutorial-prev').addEventListener('click', () => {
            this.prevStep();
        });
        
        // Skip button
        document.getElementById('tutorial-skip').addEventListener('click', () => {
            this.skipTutorial();
        });
        
        // Close button
        document.getElementById('tutorial-close').addEventListener('click', () => {
            this.closeTutorial();
        });
        
        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (!this.isActive) return;
            
            switch (e.key) {
                case 'ArrowRight':
                case 'Space':
                    e.preventDefault();
                    this.nextStep();
                    break;
                case 'ArrowLeft':
                    e.preventDefault();
                    this.prevStep();
                    break;
                case 'Escape':
                    e.preventDefault();
                    this.closeTutorial();
                    break;
            }
        });
    }

    nextStep() {
        if (this.currentStep < this.totalSteps - 1) {
            this.showStep(this.currentStep + 1);
        }
    }

    prevStep() {
        if (this.currentStep > 0) {
            this.showStep(this.currentStep - 1);
        }
    }

    skipTutorial() {
        localStorage.setItem('tutorial_preference', 'skip');
        this.closeTutorial();
        this.trackEvent('tutorial_skipped', { step: this.currentStep });
    }

    completeTutorial() {
        localStorage.setItem('budget_elasticity_tutorial_completed', 'true');
        this.closeTutorial();
        this.trackEvent('tutorial_completed');
        
        // Show completion message
        this.showCompletionMessage();
    }

    closeTutorial() {
        this.isActive = false;
        this.overlay.classList.add('hidden');
        document.body.classList.remove('tutorial-active');
        
        // Remove highlights
        document.querySelectorAll('.tutorial-highlighted').forEach(el => {
            el.classList.remove('tutorial-highlighted');
        });
        
        document.getElementById('tutorial-highlight').style.display = 'none';
    }

    showCompletionMessage() {
        const message = `
            <div class="tutorial-completion-toast">
                <div class="toast-content">
                    <i class="fas fa-check-circle text-success"></i>
                    <span>Tutorial completed! You're ready to start optimizing your campaigns.</span>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', message);
        
        setTimeout(() => {
            const toast = document.querySelector('.tutorial-completion-toast');
            if (toast) toast.remove();
        }, 5000);
    }

    trackEvent(eventName, data = {}) {
        // Analytics tracking
        if (typeof gtag !== 'undefined') {
            gtag('event', eventName, {
                event_category: 'tutorial',
                event_label: 'budget_elasticity',
                ...data
            });
        }
        
        // Internal tracking
        console.log(`Tutorial Event: ${eventName}`, data);
    }

    // Public methods for manual tutorial control
    restartTutorial() {
        localStorage.removeItem('budget_elasticity_tutorial_completed');
        this.startTutorial();
    }

    showHelp(topic) {
        // Show contextual help based on current page section
        const helpContent = this.getHelpContent(topic);
        if (helpContent) {
            this.showHelpPopup(helpContent);
        }
    }

    getHelpContent(topic) {
        const helpTopics = {
            'budget-slider': {
                title: 'Budget Allocation Help',
                content: 'Adjust your campaign budget using this slider. The optimal range varies by sector and campaign type. Watch the predictions update in real-time.'
            },
            'prediction-results': {
                title: 'Understanding Predictions',
                content: 'Response Rate shows the percentage of clients who will respond. ROI shows your return on investment. Confidence indicates prediction reliability.'
            },
            'charts': {
                title: 'Chart Interactions',
                content: 'Hover over data points for details. Use the legend to toggle data series. Click and drag to zoom in on specific areas.'
            }
        };
        
        return helpTopics[topic];
    }

    showHelpPopup(content) {
        const popup = `
            <div class="help-popup-overlay">
                <div class="help-popup">
                    <div class="help-header">
                        <h4>${content.title}</h4>
                        <button class="help-close">&times;</button>
                    </div>
                    <div class="help-content">
                        <p>${content.content}</p>
                    </div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', popup);
        
        // Bind close event
        document.querySelector('.help-close').addEventListener('click', () => {
            document.querySelector('.help-popup-overlay').remove();
        });
    }
}

// Initialize tutorial system when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.budgetTutorial = new BudgetElasticityTutorial();
});

// Add tutorial restart button to help menu
function addTutorialControls() {
    const helpMenu = document.querySelector('.help-menu');
    if (helpMenu) {
        const tutorialButton = `
            <button class="btn btn-outline btn-sm" onclick="window.budgetTutorial.restartTutorial()">
                <i class="fas fa-graduation-cap"></i> Restart Tutorial
            </button>
        `;
        helpMenu.insertAdjacentHTML('beforeend', tutorialButton);
    }
}

// Call after DOM is loaded
document.addEventListener('DOMContentLoaded', addTutorialControls);
```

### 2. Tutorial CSS Styles

Add to `static/css/style.css`:

```css
/* Tutorial System Styles */
.tutorial-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 10000;
    pointer-events: none;
}

.tutorial-overlay:not(.hidden) {
    pointer-events: all;
}

.tutorial-backdrop {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(2px);
}

.tutorial-popup {
    position: fixed;
    background: white;
    border-radius: 12px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
    max-width: 400px;
    min-width: 300px;
    z-index: 10001;
    animation: tutorialFadeIn 0.3s ease-out;
}

.tutorial-header {
    padding: 20px 20px 0;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
}

.tutorial-header h3 {
    margin: 0;
    color: #2c3e50;
    font-size: 1.2rem;
    font-weight: 600;
}

.tutorial-close {
    background: none;
    border: none;
    font-size: 1.5rem;
    color: #95a5a6;
    cursor: pointer;
    padding: 0;
    width: 30px;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: all 0.2s ease;
}

.tutorial-close:hover {
    background: #ecf0f1;
    color: #7f8c8d;
}

.tutorial-content {
    padding: 20px;
}

.tutorial-content #tutorial-text {
    color: #34495e;
    line-height: 1.6;
    margin-bottom: 15px;
}

.tutorial-image {
    width: 100%;
    max-width: 300px;
    height: auto;
    border-radius: 8px;
    margin-top: 10px;
}

.tutorial-video {
    width: 100%;
    max-width: 300px;
    height: auto;
    border-radius: 8px;
    margin-top: 10px;
}

.tutorial-footer {
    padding: 0 20px 20px;
    border-top: 1px solid #ecf0f1;
    margin-top: 20px;
    padding-top: 20px;
}

.tutorial-progress {
    margin-bottom: 15px;
}

.tutorial-progress #tutorial-step-counter {
    font-size: 0.9rem;
    color: #7f8c8d;
    margin-bottom: 8px;
    display: block;
}

.progress-bar {
    width: 100%;
    height: 6px;
    background: #ecf0f1;
    border-radius: 3px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #D4AF37, #F7E7CE);
    border-radius: 3px;
    transition: width 0.3s ease;
}

.tutorial-buttons {
    display: flex;
    gap: 10px;
    justify-content: space-between;
}

.tutorial-buttons .btn {
    flex: 1;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 0.9rem;
    font-weight: 500;
    transition: all 0.2s ease;
}

.tutorial-highlight {
    position: absolute;
    border: 3px solid #D4AF37;
    border-radius: 8px;
    pointer-events: none;
    z-index: 9999;
    animation: tutorialPulse 2s infinite;
    box-shadow: 0 0 0 4px rgba(212, 175, 55, 0.3);
}

.tutorial-highlighted {
    position: relative;
    z-index: 9998 !important;
    background: rgba(255, 255, 255, 0.95) !important;
    border-radius: 8px;
}

.tutorial-pulse {
    animation: tutorialPulse 1s ease-in-out 3;
}

/* Tutorial Animations */
@keyframes tutorialFadeIn {
    from {
        opacity: 0;
        transform: scale(0.9);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}

@keyframes tutorialPulse {
    0%, 100% {
        transform: scale(1);
        opacity: 1;
    }
    50% {
        transform: scale(1.05);
        opacity: 0.8;
    }
}

/* Tutorial completion toast */
.tutorial-completion-toast {
    position: fixed;
    top: 20px;
    right: 20px;
    background: #27ae60;
    color: white;
    padding: 15px 20px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    z-index: 10002;
    animation: slideInRight 0.3s ease-out;
}

.toast-content {
    display: flex;
    align-items: center;
    gap: 10px;
}

@keyframes slideInRight {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

/* Help popup styles */
.help-popup-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
}

.help-popup {
    background: white;
    border-radius: 8px;
    max-width: 400px;
    margin: 20px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.help-header {
    padding: 20px 20px 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #ecf0f1;
    margin-bottom: 20px;
}

.help-content {
    padding: 0 20px 20px;
}

.help-close {
    background: none;
    border: none;
    font-size: 1.5rem;
    cursor: pointer;
    color: #95a5a6;
}

/* Responsive design */
@media (max-width: 768px) {
    .tutorial-popup {
        max-width: 90%;
        margin: 20px;
    }
    
    .tutorial-buttons {
        flex-direction: column;
    }
    
    .tutorial-buttons .btn {
        margin-bottom: 8px;
    }
}

/* Body class when tutorial is active */
body.tutorial-active {
    overflow: hidden;
}

/* Hidden class */
.hidden {
    display: none !important;
}
```

---

## 🎯 Integration Points

### 1. HTML Template Integration

Add to `templates/budget_elasticity.html`:

```html
<!-- Tutorial Help Button -->
<div class="help-controls">
    <button class="btn btn-outline btn-sm" onclick="window.budgetTutorial.restartTutorial()" title="Start Tutorial">
        <i class="fas fa-graduation-cap"></i> Tutorial
    </button>
    <button class="btn btn-outline btn-sm" onclick="window.budgetTutorial.showHelp('general')" title="Get Help">
        <i class="fas fa-question-circle"></i> Help
    </button>
</div>

<!-- Context-sensitive help buttons -->
<div class="control-panel">
    <div class="form-group">
        <label for="budget-slider">
            Budget Allocation 
            <button class="help-icon" onclick="window.budgetTutorial.showHelp('budget-slider')" title="Help">
                <i class="fas fa-question-circle"></i>
            </button>
        </label>
        <input type="range" id="budget-slider" min="1000" max="100000" value="10000">
    </div>
</div>
```

### 2. Flask Route Integration

Add to `app.py`:

```python
@app.route('/api/tutorial/progress', methods=['POST'])
def save_tutorial_progress():
    """Save user's tutorial progress"""
    try:
        data = request.get_json()
        user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'Not authenticated'}), 401
        
        # Save progress to database or session
        session['tutorial_progress'] = {
            'current_step': data.get('current_step', 0),
            'completed': data.get('completed', False),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify({'success': True})
    
    except Exception as e:
        logger.error(f"Tutorial progress save error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tutorial/status')
def get_tutorial_status():
    """Get user's tutorial status"""
    try:
        user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'Not authenticated'}), 401
        
        progress = session.get('tutorial_progress', {})
        
        return jsonify({
            'success': True,
            'data': {
                'completed': progress.get('completed', False),
                'current_step': progress.get('current_step', 0),
                'show_tutorial': not progress.get('completed', False)
            }
        })
    
    except Exception as e:
        logger.error(f"Tutorial status error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
```

---

## 📱 Mobile Tutorial Adaptations

### Mobile-Specific Tutorial Steps

```javascript
// Mobile tutorial adaptations
const mobileSteps = {
    "mobile_welcome": {
        "title": "Welcome to MIMI Mobile",
        "content": "The mobile version is optimized for touch interactions. Swipe and tap to navigate through your budget analysis.",
        "mobile_only": true
    },
    "mobile_gestures": {
        "title": "Touch Gestures",
        "content": "Use pinch-to-zoom on charts, swipe between sections, and tap-and-hold for context menus.",
        "mobile_only": true
    }
};

// Detect mobile and adjust tutorial
function isMobile() {
    return window.innerWidth <= 768 || /Android|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
}

// Modify tutorial for mobile
if (isMobile()) {
    // Add mobile-specific steps
    tutorialData.welcome.steps.splice(2, 0, mobileSteps.mobile_welcome);
    tutorialData.welcome.steps.splice(4, 0, mobileSteps.mobile_gestures);
}
```

---

## 📊 Tutorial Analytics

### Tracking Tutorial Effectiveness

```javascript
// Enhanced analytics tracking
class TutorialAnalytics {
    constructor() {
        this.startTime = null;
        this.stepTimes = [];
        this.interactions = [];
    }

    trackTutorialStart() {
        this.startTime = Date.now();
        this.sendEvent('tutorial_started', {
            user_agent: navigator.userAgent,
            screen_size: `${window.innerWidth}x${window.innerHeight}`,
            timestamp: new Date().toISOString()
        });
    }

    trackStepView(stepId, stepIndex) {
        const stepTime = Date.now();
        this.stepTimes.push({
            step: stepId,
            index: stepIndex,
            timestamp: stepTime,
            time_from_start: stepTime - this.startTime
        });

        this.sendEvent('tutorial_step_viewed', {
            step_id: stepId,
            step_index: stepIndex,
            time_from_start: stepTime - this.startTime
        });
    }

    trackInteraction(type, element, stepId) {
        this.interactions.push({
            type: type,
            element: element,
            step: stepId,
            timestamp: Date.now()
        });

        this.sendEvent('tutorial_interaction', {
            interaction_type: type,
            element: element,
            step_id: stepId
        });
    }

    trackCompletion(completed) {
        const totalTime = Date.now() - this.startTime;
        
        this.sendEvent('tutorial_completed', {
            completed: completed,
            total_time_ms: totalTime,
            total_steps: this.stepTimes.length,
            completion_rate: completed ? 100 : (this.stepTimes.length / 8) * 100
        });

        // Send detailed analytics
        this.sendDetailedAnalytics();
    }

    sendEvent(eventName, data) {
        // Send to Google Analytics
        if (typeof gtag !== 'undefined') {
            gtag('event', eventName, {
                event_category: 'tutorial',
                event_label: 'budget_elasticity',
                ...data
            });
        }

        // Send to internal analytics
        fetch('/api/analytics/tutorial', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                event: eventName,
                data: data,
                timestamp: new Date().toISOString()
            })
        }).catch(err => console.log('Analytics error:', err));
    }

    sendDetailedAnalytics() {
        const analytics = {
            step_times: this.stepTimes,
            interactions: this.interactions,
            total_duration: Date.now() - this.startTime,
            user_agent: navigator.userAgent,
            screen_size: `${window.innerWidth}x${window.innerHeight}`
        };

        fetch('/api/analytics/tutorial/detailed', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(analytics)
        }).catch(err => console.log('Detailed analytics error:', err));
    }
}
```

---

**This interactive tutorial system provides comprehensive onboarding for new users while maintaining flexibility for different learning styles and device types. The system tracks user engagement and provides valuable insights for continuous improvement.**
