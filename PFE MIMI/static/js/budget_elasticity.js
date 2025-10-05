/**
 * Budget Elasticity Analysis - JavaScript Module
 * Comprehensive functionality for budget elasticity page
 * 
 * Features:
 * - Budget slider controls with real-time updates
 * - AJAX calls to Flask API endpoints
 * - Dynamic chart updates
 * - Form validation and error handling
 * - Loading states and progress indicators
 * - Export functionality
 */

// Global variables and configuration
const BudgetElasticity = {
    // Configuration
    config: {
        apiEndpoints: {
            predict: '/api/predict-elasticity',
            analyze: '/budget-elasticity'
        },
        debounceDelay: 500,
        animationDuration: 300,
        chartColors: {
            primary: '#D4AF37',
            secondary: '#F7E7CE',
            success: '#28a745',
            info: '#17a2b8',
            warning: '#ffc107',
            danger: '#dc3545'
        }
    },

    // State management
    state: {
        isLoading: false,
        currentPrediction: null,
        charts: {
            elasticity: null,
            comparison: null,
            roi: null
        },
        debounceTimers: {},
        formData: {},

        // Advanced UI state
        comparisonMode: false,
        scenarios: new Map(),
        currentScenario: null,
        tourActive: false,
        tourStep: 0,
        helpVisible: false,
        customizationMode: false,

        // Undo/Redo system
        history: [],
        historyIndex: -1,
        maxHistorySize: 50,

        // Drag and drop
        draggedElement: null,
        dropZoneActive: false,

        // Search and filter
        searchQuery: '',
        activeFilters: new Set(),
        searchResults: []
    },

    // Cache for API responses
    cache: new Map(),

    // User preferences
    preferences: {
        dashboardLayout: 'masonry',
        theme: 'default',
        widgetVisibility: {
            kpiCards: true,
            roiChart: true,
            segmentChart: true,
            budgetChart: true
        },
        autoSave: true,
        tourCompleted: false
    },

    // Tour system configuration
    tourSteps: [
        {
            target: '.page-header',
            title: 'Welcome to Budget Elasticity Analysis',
            description: 'This powerful tool helps you optimize marketing budget allocation using AI-powered elasticity modeling.',
            position: 'bottom'
        },
        {
            target: '#budgetControlPanel',
            title: 'Budget Control Panel',
            description: 'Use these controls to set your campaign parameters. The budget slider provides real-time elasticity feedback.',
            position: 'right'
        },
        {
            target: '#kpiDashboard',
            title: 'KPI Dashboard',
            description: 'Monitor key performance indicators including ROI, response rate, and revenue projections.',
            position: 'bottom'
        },
        {
            target: '#elasticityChart',
            title: 'Elasticity Visualization',
            description: 'Interactive charts show how budget changes affect campaign performance. Click and drag to explore.',
            position: 'top'
        },
        {
            target: '#comparisonModeBtn',
            title: 'Comparison Mode',
            description: 'Compare multiple scenarios side-by-side to find the optimal budget allocation.',
            position: 'bottom'
        },
        {
            target: '#globalSearch',
            title: 'Advanced Search',
            description: 'Search across scenarios, predictions, and insights with intelligent filtering.',
            position: 'bottom'
        },
        {
            target: '#customizeDashboardBtn',
            title: 'Dashboard Customization',
            description: 'Personalize your dashboard layout, themes, and widget visibility.',
            position: 'bottom'
        },
        {
            target: '#keyboardShortcutsBtn',
            title: 'Keyboard Shortcuts',
            description: 'Use keyboard shortcuts for faster navigation and analysis. Press Ctrl+? to view all shortcuts.',
            position: 'bottom'
        }
    ],

    // Initialize the module
    init() {
        console.log('Initializing Budget Elasticity module...');
        this.bindEvents();
        this.initializeSliders();
        this.initializeFormValidation();
        this.initializeCharts();
        this.initializeTooltips();
        this.loadInitialData();

        // Initialize advanced UI components
        this.initializeTourSystem();
        this.initializeComparisonMode();
        this.initializeDragAndDrop();
        this.initializeSearchSystem();
        this.initializeCustomization();
        this.initializeUndoRedo();
        this.initializeAutoSave();
        this.initializeAccessibility();
        this.setupAdvancedKeyboardShortcuts();

        // Load user preferences
        this.loadUserPreferences();

        // Check if user needs onboarding
        if (!this.preferences.tourCompleted) {
            setTimeout(() => this.showWelcomeMessage(), 1000);
        }

        console.log('Budget Elasticity module initialized successfully');
    },

    // Event binding
    bindEvents() {
        // Form submission
        const form = document.getElementById('budgetForm');
        if (form) {
            form.addEventListener('submit', (e) => this.handleFormSubmit(e));
        }

        // Real-time API testing
        const apiTestBtn = document.getElementById('apiTestBtn');
        if (apiTestBtn) {
            apiTestBtn.addEventListener('click', (e) => this.testApiEndpoint(e));
        }

        // Export functionality
        const exportBtn = document.getElementById('exportBtn');
        if (exportBtn) {
            exportBtn.addEventListener('click', (e) => this.exportResults(e));
        }

        // Chart controls
        const downloadChartBtn = document.getElementById('downloadChart');
        if (downloadChartBtn) {
            downloadChartBtn.addEventListener('click', (e) => this.downloadChart(e));
        }

        const fullscreenChartBtn = document.getElementById('fullscreenChart');
        if (fullscreenChartBtn) {
            fullscreenChartBtn.addEventListener('click', (e) => this.toggleFullscreenChart(e));
        }

        // Reset functionality
        const resetBtn = document.getElementById('resetBtn');
        if (resetBtn) {
            resetBtn.addEventListener('click', (e) => this.resetForm(e));
        }

        // Real-time prediction updates
        this.bindRealtimeUpdates();
    },

    // Initialize budget sliders with real-time updates
    initializeSliders() {
        const sliders = [
            { id: 'budgetSlider', input: 'budget', display: 'budgetValue', format: 'currency' },
            { id: 'clientsSlider', input: 'clients', display: 'clientsValue', format: 'number' }
        ];

        sliders.forEach(slider => {
            const sliderElement = document.getElementById(slider.id);
            const inputElement = document.getElementById(slider.input);
            const displayElement = document.getElementById(slider.display);

            if (sliderElement && inputElement && displayElement) {
                // Sync slider with input
                sliderElement.addEventListener('input', (e) => {
                    const value = e.target.value;
                    inputElement.value = value;
                    this.updateSliderDisplay(displayElement, value, slider.format);
                    this.updateSliderProgress(sliderElement);
                    this.debouncedPredictionUpdate();
                });

                // Sync input with slider
                inputElement.addEventListener('input', (e) => {
                    const value = e.target.value;
                    sliderElement.value = value;
                    this.updateSliderDisplay(displayElement, value, slider.format);
                    this.updateSliderProgress(sliderElement);
                    this.debouncedPredictionUpdate();
                });

                // Initialize display
                this.updateSliderDisplay(displayElement, sliderElement.value, slider.format);
                this.updateSliderProgress(sliderElement);
            }
        });
    },

    // Update slider display value
    updateSliderDisplay(element, value, format) {
        if (!element) return;
        
        let formattedValue;
        switch (format) {
            case 'currency':
                formattedValue = new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: 'USD',
                    minimumFractionDigits: 0,
                    maximumFractionDigits: 0
                }).format(value);
                break;
            case 'number':
                formattedValue = new Intl.NumberFormat('en-US').format(value);
                break;
            default:
                formattedValue = value;
        }
        
        element.textContent = formattedValue;
        
        // Add animation class
        element.classList.add('budget-counter', 'animate');
        setTimeout(() => element.classList.remove('animate'), 300);
    },

    // Update slider progress indicator
    updateSliderProgress(slider) {
        if (!slider) return;
        
        const min = parseFloat(slider.min);
        const max = parseFloat(slider.max);
        const value = parseFloat(slider.value);
        const progress = ((value - min) / (max - min)) * 100;
        
        slider.style.setProperty('--slider-progress', `${progress}%`);
    },

    // Debounced prediction update
    debouncedPredictionUpdate() {
        clearTimeout(this.state.debounceTimers.prediction);
        this.state.debounceTimers.prediction = setTimeout(() => {
            this.updateRealtimePrediction();
        }, this.config.debounceDelay);
    },

    // Real-time prediction update
    async updateRealtimePrediction() {
        if (this.state.isLoading) return;

        const formData = this.getFormData();
        if (!this.isValidFormData(formData)) return;

        try {
            this.showLoadingState('prediction');
            const prediction = await this.callPredictionAPI(formData);
            this.updatePredictionDisplay(prediction);
            this.updateKPICards(prediction);
        } catch (error) {
            console.error('Real-time prediction error:', error);
            this.showError('Failed to update prediction. Please try again.');
        } finally {
            this.hideLoadingState('prediction');
        }
    },

    // Get form data
    getFormData() {
        const form = document.getElementById('budgetForm');
        if (!form) return {};

        const formData = new FormData(form);
        const data = {};
        
        for (let [key, value] of formData.entries()) {
            data[key] = value;
        }
        
        return data;
    },

    // Validate form data
    isValidFormData(data) {
        const required = ['city', 'sector', 'campaign_type', 'budget_allocation_percentage'];
        return required.every(field => data[field] && data[field].toString().trim() !== '');
    },

    // Call prediction API
    async callPredictionAPI(data) {
        const cacheKey = JSON.stringify(data);
        
        // Check cache first
        if (this.cache.has(cacheKey)) {
            return this.cache.get(cacheKey);
        }

        const response = await fetch(this.config.apiEndpoints.predict, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error(`API request failed: ${response.status} ${response.statusText}`);
        }

        const result = await response.json();
        
        // Cache the result
        this.cache.set(cacheKey, result);
        
        return result;
    },

    // Update prediction display
    updatePredictionDisplay(prediction) {
        if (!prediction) return;

        this.state.currentPrediction = prediction;

        // Update main result cards with new IDs
        const responseRateValue = document.getElementById('responseRateValue');
        const revenueValue = document.getElementById('revenueValue');
        const roiValue = document.getElementById('roiValue');
        const profitValue = document.getElementById('profitValue');

        if (responseRateValue) {
            responseRateValue.textContent = prediction.response_rate ? `${(prediction.response_rate * 100).toFixed(2)}%` : '0.00%';
            responseRateValue.classList.add('budget-counter', 'animate');
            setTimeout(() => responseRateValue.classList.remove('animate'), 300);
        }

        if (revenueValue) {
            revenueValue.textContent = prediction.revenue_generated ? `$${prediction.revenue_generated.toLocaleString()}` : '$0';
            revenueValue.classList.add('budget-counter', 'animate');
            setTimeout(() => revenueValue.classList.remove('animate'), 300);
        }

        if (roiValue) {
            roiValue.textContent = prediction.roi ? `${(prediction.roi * 100).toFixed(2)}%` : '0.00%';
            roiValue.classList.add('budget-counter', 'animate');
            setTimeout(() => roiValue.classList.remove('animate'), 300);
        }

        if (profitValue) {
            profitValue.textContent = prediction.profit ? `$${prediction.profit.toLocaleString()}` : '$0';
            profitValue.classList.add('budget-counter', 'animate');
            setTimeout(() => profitValue.classList.remove('animate'), 300);
        }

        // Update card styling based on values
        this.updateCardStyling(prediction);

        // Update detailed metrics
        this.updateDetailedMetrics(prediction);
    },

    // Update card styling based on prediction values
    updateCardStyling(prediction) {
        // Update ROI card styling
        const roiCard = document.getElementById('roiCard');
        const roiIcon = document.getElementById('roiIcon');
        const roiText = document.getElementById('roiText');

        if (roiCard && roiIcon && roiText) {
            if (prediction.roi > 0) {
                roiCard.className = 'result-card success';
                roiIcon.className = 'fas fa-arrow-up';
                roiText.textContent = 'Profitable';
            } else {
                roiCard.className = 'result-card danger';
                roiIcon.className = 'fas fa-arrow-down';
                roiText.textContent = 'Loss expected';
            }
        }

        // Update profit card styling
        const profitCard = document.getElementById('profitCard');
        const profitIcon = document.getElementById('profitIcon');

        if (profitCard && profitIcon) {
            if (prediction.profit > 0) {
                profitCard.className = 'result-card success';
                profitIcon.className = 'fas fa-plus';
            } else {
                profitCard.className = 'result-card danger';
                profitIcon.className = 'fas fa-minus';
            }
        }
    },

    // Update detailed metrics section
    updateDetailedMetrics(prediction) {
        const budgetPerClientValue = document.getElementById('budgetPerClientValue');
        const costPerAcquisitionValue = document.getElementById('costPerAcquisitionValue');
        const revenuePerClientValue = document.getElementById('revenuePerClientValue');
        const conversionRateValue = document.getElementById('conversionRateValue');

        if (budgetPerClientValue) {
            budgetPerClientValue.textContent = prediction.budget_per_client ? `$${prediction.budget_per_client.toFixed(2)}` : '$0.00';
        }

        if (costPerAcquisitionValue) {
            costPerAcquisitionValue.textContent = prediction.cost_per_acquisition ? `$${prediction.cost_per_acquisition.toFixed(2)}` : '$0.00';
        }

        if (revenuePerClientValue && prediction.client_count > 0) {
            const revenuePerClient = prediction.revenue_generated / prediction.client_count;
            revenuePerClientValue.textContent = `$${revenuePerClient.toFixed(2)}`;
        } else if (revenuePerClientValue) {
            revenuePerClientValue.textContent = '$0.00';
        }

        if (conversionRateValue) {
            conversionRateValue.textContent = prediction.response_rate ? `${(prediction.response_rate * 100).toFixed(2)}%` : '0.00%';
        }
    },

    // Update KPI cards with animation
    updateKPICards(prediction) {
        if (!prediction) return;

        const kpiCards = document.querySelectorAll('.budget-kpi-card');
        kpiCards.forEach((card, index) => {
            card.classList.add('budget-stagger-item');
            card.style.animationDelay = `${index * 0.1}s`;
        });

        // Update individual KPI values
        this.animateKPIValue('kpi-roi-value', prediction.roi, 'percentage');
        this.animateKPIValue('kpi-response-value', prediction.response_rate, 'percentage');
        this.animateKPIValue('kpi-revenue-value', prediction.revenue_generated, 'currency');
        this.animateKPIValue('kpi-efficiency-value', prediction.budget_per_client, 'currency');
    },

    // Animate KPI value changes
    animateKPIValue(elementId, value, format) {
        const element = document.getElementById(elementId);
        if (!element || value === undefined) return;

        const currentValue = parseFloat(element.dataset.value || 0);
        const targetValue = parseFloat(value);
        
        if (currentValue === targetValue) return;

        element.dataset.value = targetValue;
        
        // Animate the counter
        this.animateCounter(element, currentValue, targetValue, format);
    },

    // Counter animation
    animateCounter(element, start, end, format) {
        const duration = 1000;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing function (ease-out)
            const easeOut = 1 - Math.pow(1 - progress, 3);
            const current = start + (end - start) * easeOut;
            
            let formattedValue;
            switch (format) {
                case 'percentage':
                    formattedValue = `${(current * 100).toFixed(2)}%`;
                    break;
                case 'currency':
                    formattedValue = new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: 'USD',
                        minimumFractionDigits: 0,
                        maximumFractionDigits: 0
                    }).format(current);
                    break;
                default:
                    formattedValue = Math.round(current).toLocaleString();
            }
            
            element.textContent = formattedValue;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }
};

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    BudgetElasticity.init();
});

    // Form validation
    initializeFormValidation() {
        const form = document.getElementById('budgetForm');
        if (!form) return;

        // Real-time validation for all inputs
        const inputs = form.querySelectorAll('input, select');
        inputs.forEach(input => {
            input.addEventListener('blur', (e) => this.validateField(e.target));
            input.addEventListener('input', (e) => this.clearFieldError(e.target));
        });

        // Custom validation rules
        this.validationRules = {
            budget: {
                required: true,
                min: 100,
                max: 10000,
                message: 'Budget must be between $100 and $10,000'
            },
            clients: {
                required: true,
                min: 10,
                max: 1000,
                message: 'Client count must be between 10 and 1,000'
            },
            city: {
                required: true,
                message: 'Please select a city'
            },
            sector: {
                required: true,
                message: 'Please select a sector'
            },
            campaign_type: {
                required: true,
                message: 'Please select a campaign type'
            },
            budget_allocation_percentage: {
                required: true,
                min: 0,
                max: 100,
                message: 'Please enter a valid budget allocation percentage (0-100%)'
            }
        };
    },

    // Validate individual field
    validateField(field) {
        const rule = this.validationRules[field.name];
        if (!rule) return true;

        const value = field.value.trim();
        let isValid = true;
        let message = '';

        // Required validation
        if (rule.required && !value) {
            isValid = false;
            message = rule.message || `${field.name} is required`;
        }

        // Numeric validations
        if (isValid && (rule.min !== undefined || rule.max !== undefined)) {
            const numValue = parseFloat(value);
            if (isNaN(numValue)) {
                isValid = false;
                message = `${field.name} must be a valid number`;
            } else if (rule.min !== undefined && numValue < rule.min) {
                isValid = false;
                message = rule.message || `${field.name} must be at least ${rule.min}`;
            } else if (rule.max !== undefined && numValue > rule.max) {
                isValid = false;
                message = rule.message || `${field.name} must be at most ${rule.max}`;
            }
        }

        // Update field UI
        this.updateFieldValidation(field, isValid, message);
        return isValid;
    },

    // Update field validation UI
    updateFieldValidation(field, isValid, message) {
        const wrapper = field.closest('.budget-input-group') || field.closest('.form-group');
        if (!wrapper) return;

        // Remove existing validation classes
        field.classList.remove('is-valid', 'is-invalid');
        wrapper.classList.remove('has-error', 'has-success');

        // Remove existing feedback
        const existingFeedback = wrapper.querySelector('.budget-feedback');
        if (existingFeedback) {
            existingFeedback.remove();
        }

        if (isValid) {
            field.classList.add('is-valid');
            wrapper.classList.add('has-success');
        } else {
            field.classList.add('is-invalid');
            wrapper.classList.add('has-error');

            // Add error message
            const feedback = document.createElement('div');
            feedback.className = 'budget-feedback budget-feedback-invalid';
            feedback.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;
            wrapper.appendChild(feedback);

            // Add shake animation
            field.classList.add('budget-error-shake');
            setTimeout(() => field.classList.remove('budget-error-shake'), 600);
        }
    },

    // Clear field error
    clearFieldError(field) {
        field.classList.remove('is-invalid');
        const wrapper = field.closest('.budget-input-group') || field.closest('.form-group');
        if (wrapper) {
            wrapper.classList.remove('has-error');
            const feedback = wrapper.querySelector('.budget-feedback-invalid');
            if (feedback) {
                feedback.remove();
            }
        }
    },

    // Validate entire form
    validateForm() {
        const form = document.getElementById('budgetForm');
        if (!form) return false;

        let isValid = true;
        const inputs = form.querySelectorAll('input, select');

        inputs.forEach(input => {
            if (!this.validateField(input)) {
                isValid = false;
            }
        });

        return isValid;
    },

    // Handle form submission
    async handleFormSubmit(e) {
        e.preventDefault();

        if (this.state.isLoading) return;

        // Validate form
        if (!this.validateForm()) {
            this.showError('Please correct the errors in the form before submitting.');
            return;
        }

        const formData = this.getFormData();

        try {
            this.showLoadingState('form');
            this.showProgressIndicator();

            const response = await fetch(this.config.apiEndpoints.analyze, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: new URLSearchParams(formData)
            });

            if (!response.ok) {
                throw new Error(`Request failed: ${response.status} ${response.statusText}`);
            }

            const result = await response.json();

            if (result.success) {
                this.handleSuccessfulAnalysis(result);
                this.showSuccess('Analysis completed successfully!');
            } else {
                throw new Error(result.error || 'Analysis failed');
            }

        } catch (error) {
            console.error('Form submission error:', error);
            this.showError(`Analysis failed: ${error.message}`);
        } finally {
            this.hideLoadingState('form');
            this.hideProgressIndicator();
        }
    },

    // Handle successful analysis
    handleSuccessfulAnalysis(result) {
        // Update all comprehensive charts
        this.updateAllCharts(result);

        // Update legacy charts for backward compatibility
        if (result.elasticity_analysis) {
            this.updateElasticityChart(result.elasticity_analysis);
        }

        if (result.predictions) {
            this.updatePredictionDisplay(result.predictions);
            this.updateKPICards(result.predictions);
        }

        // Show results section
        this.showResultsSection();

        // Scroll to results
        const resultsSection = document.getElementById('resultsSection');
        if (resultsSection) {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    },

    // Show/hide results section
    showResultsSection() {
        const resultsSection = document.getElementById('resultsSection');
        const emptyState = document.querySelector('.empty-state');

        if (resultsSection) {
            resultsSection.style.display = 'block';
            resultsSection.classList.add('budget-fade-in');
        }

        if (emptyState) {
            emptyState.style.display = 'none';
        }
    },

    // Initialize charts
    initializeCharts() {
        // Initialize Chart.js defaults
        if (typeof Chart !== 'undefined') {
            Chart.defaults.font.family = 'Inter, system-ui, sans-serif';
            Chart.defaults.color = '#6B7280';
            Chart.defaults.borderColor = '#E5E7EB';
            Chart.defaults.backgroundColor = 'rgba(212, 175, 55, 0.1)';

            // Register Chart.js plugins
            this.registerChartPlugins();

            // Initialize all chart containers
            this.initializeAllCharts();
        }
    },

    // Register custom Chart.js plugins
    registerChartPlugins() {
        // Custom zoom and pan plugin configuration
        if (typeof Chart !== 'undefined' && Chart.register) {
            // Register zoom plugin if available
            if (typeof chartjsPluginZoom !== 'undefined') {
                Chart.register(chartjsPluginZoom);
            }
        }

        // Custom tooltip plugin for enhanced information
        Chart.register({
            id: 'customTooltip',
            beforeTooltipDraw: function(chart, args, options) {
                const tooltip = args.tooltip;
                if (tooltip.opacity === 0) return;

                // Add custom styling to tooltips
                tooltip.options.backgroundColor = 'rgba(0, 0, 0, 0.9)';
                tooltip.options.titleColor = '#D4AF37';
                tooltip.options.bodyColor = '#ffffff';
                tooltip.options.borderColor = '#D4AF37';
                tooltip.options.borderWidth = 2;
                tooltip.options.cornerRadius = 8;
            }
        });

        // Custom legend plugin for better styling
        Chart.register({
            id: 'customLegend',
            beforeDraw: function(chart, args, options) {
                const legend = chart.legend;
                if (legend && legend.legendItems) {
                    legend.legendItems.forEach(item => {
                        item.fillStyle = item.strokeStyle;
                    });
                }
            }
        });
    },

    // Initialize all chart containers
    initializeAllCharts() {
        // Initialize chart containers with placeholders
        this.createChartPlaceholders();

        // Set up chart resize observers
        this.setupChartResizeObservers();
    },

    // Create chart placeholders
    createChartPlaceholders() {
        const chartConfigs = [
            { id: 'roiTrendChart', title: 'ROI Trend Analysis', type: 'line' },
            { id: 'segmentComparisonChart', title: 'Segment Comparison', type: 'bar' },
            { id: 'budgetAllocationChart', title: 'Budget Allocation', type: 'pie' },
            { id: 'timeSeriesChart', title: 'Historical Performance', type: 'line' }
        ];

        chartConfigs.forEach(config => {
            const canvas = document.getElementById(config.id);
            if (canvas && !this.state.charts[config.id]) {
                this.state.charts[config.id] = null;
                this.createChartPlaceholder(canvas, config);
            }
        });
    },

    // Create individual chart placeholder
    createChartPlaceholder(canvas, config) {
        const ctx = canvas.getContext('2d');
        const container = canvas.closest('.chart-container');

        if (container) {
            // Add loading state
            container.classList.add('chart-placeholder');

            // Add placeholder content if not exists
            let placeholder = container.querySelector('.chart-placeholder-content');
            if (!placeholder) {
                placeholder = document.createElement('div');
                placeholder.className = 'chart-placeholder-content';
                placeholder.innerHTML = `
                    <div class="placeholder-icon">
                        <i class="fas fa-chart-${config.type === 'pie' ? 'pie' : config.type === 'bar' ? 'bar' : 'line'}"></i>
                    </div>
                    <h4>${config.title}</h4>
                    <p>Chart will appear here after analysis</p>
                `;
                container.appendChild(placeholder);
            }
        }
    },

    // Setup chart resize observers
    setupChartResizeObservers() {
        if (typeof ResizeObserver !== 'undefined') {
            const resizeObserver = new ResizeObserver(entries => {
                entries.forEach(entry => {
                    const canvas = entry.target.querySelector('canvas');
                    if (canvas) {
                        const chartId = canvas.id;
                        const chart = this.state.charts[chartId];
                        if (chart) {
                            chart.resize();
                        }
                    }
                });
            });

            // Observe all chart containers
            document.querySelectorAll('.chart-container').forEach(container => {
                resizeObserver.observe(container);
            });
        }
    },

    // Update elasticity chart
    updateElasticityChart(data) {
        const ctx = document.getElementById('elasticityChart');
        if (!ctx || !data) return;

        // Destroy existing chart
        if (this.state.charts.elasticity) {
            this.state.charts.elasticity.destroy();
        }

        // Show chart loading
        this.showChartLoading('elasticityChart');

        setTimeout(() => {
            this.state.charts.elasticity = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.map(d => `${d.budget_multiplier}x`),
                    datasets: [{
                        label: 'ROI (%)',
                        data: data.map(d => (d.roi * 100).toFixed(2)),
                        borderColor: this.config.chartColors.primary,
                        backgroundColor: this.config.chartColors.primary + '20',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: this.config.chartColors.primary,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 8
                    }, {
                        label: 'Response Rate (%)',
                        data: data.map(d => (d.response_rate * 100).toFixed(2)),
                        borderColor: this.config.chartColors.success,
                        backgroundColor: this.config.chartColors.success + '20',
                        borderWidth: 3,
                        fill: false,
                        tension: 0.4,
                        pointBackgroundColor: this.config.chartColors.success,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000,
                        easing: 'easeOutQuart'
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    },
                    plugins: {
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                padding: 20,
                                font: {
                                    size: 12,
                                    weight: '600'
                                }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.9)',
                            titleColor: '#ffffff',
                            bodyColor: '#ffffff',
                            borderColor: this.config.chartColors.primary,
                            borderWidth: 1,
                            cornerRadius: 8,
                            displayColors: true,
                            callbacks: {
                                title: function(context) {
                                    return `Budget Multiplier: ${context[0].label}`;
                                },
                                label: function(context) {
                                    return `${context.dataset.label}: ${context.parsed.y}%`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Budget Multiplier',
                                font: {
                                    size: 14,
                                    weight: 'bold'
                                }
                            },
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Percentage (%)',
                                font: {
                                    size: 14,
                                    weight: 'bold'
                                }
                            },
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            }
                        }
                    }
                }
            });

            this.hideChartLoading('elasticityChart');
        }, 500);
    },

    // ===== COMPREHENSIVE CHART CREATION FUNCTIONS =====



    // 2. ROI Trend Chart: Return on Investment Across Budget Levels
    createROITrendChart(data) {
        const ctx = document.getElementById('roiTrendChart');
        if (!ctx || !data) return;

        if (this.state.charts.roiTrendChart) {
            this.state.charts.roiTrendChart.destroy();
        }

        this.showChartLoading('roiTrendChart');

        setTimeout(() => {
            this.state.charts.roiTrendChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.map(d => `${d.budget_multiplier}x`),
                    datasets: [{
                        label: 'ROI (%)',
                        data: data.map(d => (d.roi * 100).toFixed(2)),
                        borderColor: this.config.chartColors.success,
                        backgroundColor: this.config.chartColors.success + '25',
                        borderWidth: 4,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: this.config.chartColors.success,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 3,
                        pointRadius: 8,
                        pointHoverRadius: 12
                    }, {
                        label: 'Profit Margin (%)',
                        data: data.map(d => ((d.revenue_generated - d.budget_amount) / d.revenue_generated * 100).toFixed(2)),
                        borderColor: this.config.chartColors.warning,
                        backgroundColor: this.config.chartColors.warning + '20',
                        borderWidth: 3,
                        fill: false,
                        tension: 0.3,
                        pointBackgroundColor: this.config.chartColors.warning,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 10
                    }, {
                        label: 'Break-even Line',
                        data: data.map(() => 0),
                        borderColor: '#EF4444',
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        borderDash: [10, 5],
                        fill: false,
                        pointRadius: 0,
                        pointHoverRadius: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000,
                        easing: 'easeOutCubic',
                        onComplete: () => this.hideChartLoading('roiTrendChart')
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'ROI Trend Analysis',
                            font: { size: 16, weight: 'bold' },
                            color: '#1F2937',
                            padding: 20
                        },
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                padding: 25,
                                font: { size: 13, weight: '600' }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.9)',
                            titleColor: this.config.chartColors.success,
                            bodyColor: '#ffffff',
                            borderColor: this.config.chartColors.success,
                            borderWidth: 2,
                            cornerRadius: 12,
                            padding: 15,
                            callbacks: {
                                title: (context) => `Budget Level: ${context[0].label}`,
                                label: (context) => {
                                    const value = parseFloat(context.parsed.y);
                                    return `${context.dataset.label}: ${value.toFixed(2)}%`;
                                },
                                afterBody: (context) => {
                                    const dataIndex = context[0].dataIndex;
                                    const dataPoint = data[dataIndex];
                                    return [
                                        '',
                                        `Investment: ${this.formatCurrency(dataPoint.budget_amount)}`,
                                        `Revenue: ${this.formatCurrency(dataPoint.revenue_generated)}`,
                                        `Net Profit: ${this.formatCurrency(dataPoint.revenue_generated - dataPoint.budget_amount)}`
                                    ];
                                }
                            }
                        },
                        zoom: {
                            zoom: {
                                wheel: { enabled: true },
                                pinch: { enabled: true },
                                mode: 'xy'
                            },
                            pan: {
                                enabled: true,
                                mode: 'xy'
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Budget Multiplier',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                display: true,
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Return on Investment (%)',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            },
                            ticks: {
                                callback: function(value) {
                                    return value.toFixed(1) + '%';
                                }
                            }
                        }
                    }
                }
            });
        }, 400);
    },

    // 3. Segment Comparison Chart: Compare Elasticity Across Client Segments
    createSegmentComparisonChart(segmentData) {
        const ctx = document.getElementById('segmentComparisonChart');
        if (!ctx || !segmentData) return;

        if (this.state.charts.segmentComparisonChart) {
            this.state.charts.segmentComparisonChart.destroy();
        }

        this.showChartLoading('segmentComparisonChart');

        // Prepare data for different segments
        const segments = Object.keys(segmentData);
        const metrics = ['roi', 'response_rate', 'revenue_per_client'];

        const datasets = metrics.map((metric, index) => {
            const colors = [this.config.chartColors.primary, this.config.chartColors.success, this.config.chartColors.info];
            return {
                label: this.formatMetricLabel(metric),
                data: segments.map(segment => {
                    const value = segmentData[segment][metric];
                    return metric.includes('rate') || metric === 'roi' ? (value * 100).toFixed(2) : value;
                }),
                backgroundColor: colors[index] + '80',
                borderColor: colors[index],
                borderWidth: 2,
                borderRadius: 6,
                borderSkipped: false
            };
        });

        setTimeout(() => {
            this.state.charts.segmentComparisonChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: segments.map(s => this.formatSegmentLabel(s)),
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2200,
                        easing: 'easeOutBounce',
                        onComplete: () => this.hideChartLoading('segmentComparisonChart')
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Segment Performance Comparison',
                            font: { size: 16, weight: 'bold' },
                            color: '#1F2937',
                            padding: 20
                        },
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                padding: 25,
                                font: { size: 13, weight: '600' }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.9)',
                            titleColor: this.config.chartColors.primary,
                            bodyColor: '#ffffff',
                            borderColor: this.config.chartColors.primary,
                            borderWidth: 2,
                            cornerRadius: 12,
                            padding: 15,
                            callbacks: {
                                title: (context) => `Segment: ${context[0].label}`,
                                label: (context) => {
                                    const value = parseFloat(context.parsed.y);
                                    const metric = context.dataset.label;
                                    const suffix = metric.includes('Rate') || metric.includes('ROI') ? '%' :
                                                 metric.includes('Revenue') ? '' : '';
                                    const formattedValue = metric.includes('Revenue') ?
                                                         this.formatCurrency(value) : value.toFixed(2) + suffix;
                                    return `${metric}: ${formattedValue}`;
                                },
                                afterBody: (context) => {
                                    const segmentIndex = context[0].dataIndex;
                                    const segment = segments[segmentIndex];
                                    const data = segmentData[segment];
                                    return [
                                        '',
                                        `Total Clients: ${data.total_clients?.toLocaleString() || 'N/A'}`,
                                        `Avg Budget: ${this.formatCurrency(data.avg_budget || 0)}`,
                                        `Conversion Rate: ${((data.conversion_rate || 0) * 100).toFixed(2)}%`
                                    ];
                                }
                            }
                        },
                        zoom: {
                            zoom: {
                                wheel: { enabled: true },
                                pinch: { enabled: true },
                                mode: 'y'
                            },
                            pan: {
                                enabled: true,
                                mode: 'y'
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Client Segments',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                display: false
                            },
                            ticks: {
                                color: '#6B7280',
                                font: { size: 12 }
                            }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Performance Metrics',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            },
                            ticks: {
                                color: '#6B7280',
                                font: { size: 12 }
                            }
                        }
                    }
                }
            });
        }, 500);
    },

    // 4. Budget Allocation Pie Chart: Show Optimal Budget Distribution
    createBudgetAllocationChart(allocationData) {
        const ctx = document.getElementById('budgetAllocationChart');
        if (!ctx || !allocationData) return;

        if (this.state.charts.budgetAllocationChart) {
            this.state.charts.budgetAllocationChart.destroy();
        }

        this.showChartLoading('budgetAllocationChart');

        // Prepare pie chart data
        const labels = Object.keys(allocationData);
        const data = Object.values(allocationData).map(item => item.allocation_percentage);
        const backgroundColors = [
            this.config.chartColors.primary + 'CC',
            this.config.chartColors.success + 'CC',
            this.config.chartColors.info + 'CC',
            this.config.chartColors.warning + 'CC',
            this.config.chartColors.danger + 'CC'
        ];

        setTimeout(() => {
            this.state.charts.budgetAllocationChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: labels.map(l => this.formatAllocationLabel(l)),
                    datasets: [{
                        data: data,
                        backgroundColor: backgroundColors.slice(0, labels.length),
                        borderColor: backgroundColors.slice(0, labels.length).map(color => color.replace('CC', 'FF')),
                        borderWidth: 3,
                        hoverBorderWidth: 5,
                        hoverOffset: 15
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2000,
                        easing: 'easeOutElastic',
                        onComplete: () => this.hideChartLoading('budgetAllocationChart')
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Optimal Budget Allocation',
                            font: { size: 16, weight: 'bold' },
                            color: '#1F2937',
                            padding: 20
                        },
                        legend: {
                            position: 'right',
                            labels: {
                                usePointStyle: true,
                                padding: 20,
                                font: { size: 13, weight: '600' },
                                generateLabels: function(chart) {
                                    const data = chart.data;
                                    if (data.labels.length && data.datasets.length) {
                                        return data.labels.map((label, i) => {
                                            const value = data.datasets[0].data[i];
                                            return {
                                                text: `${label}: ${value.toFixed(1)}%`,
                                                fillStyle: data.datasets[0].backgroundColor[i],
                                                strokeStyle: data.datasets[0].borderColor[i],
                                                lineWidth: data.datasets[0].borderWidth,
                                                pointStyle: 'circle',
                                                hidden: false,
                                                index: i
                                            };
                                        });
                                    }
                                    return [];
                                }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.9)',
                            titleColor: this.config.chartColors.primary,
                            bodyColor: '#ffffff',
                            borderColor: this.config.chartColors.primary,
                            borderWidth: 2,
                            cornerRadius: 12,
                            padding: 15,
                            callbacks: {
                                title: (context) => context[0].label,
                                label: (context) => {
                                    const percentage = context.parsed;
                                    const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                    const amount = (percentage / 100) * (allocationData.total_budget || 10000);
                                    return [
                                        `Allocation: ${percentage.toFixed(1)}%`,
                                        `Amount: ${this.formatCurrency(amount)}`
                                    ];
                                },
                                afterBody: (context) => {
                                    const label = labels[context[0].dataIndex];
                                    const allocation = allocationData[label];
                                    return [
                                        '',
                                        `Expected ROI: ${((allocation.expected_roi || 0) * 100).toFixed(2)}%`,
                                        `Risk Level: ${allocation.risk_level || 'Medium'}`,
                                        `Priority: ${allocation.priority || 'Normal'}`
                                    ];
                                }
                            }
                        }
                    },
                    cutout: '40%',
                    radius: '90%'
                }
            });
        }, 600);
    },

    // 5. Time Series Chart: Historical Performance with Projections
    createTimeSeriesChart(timeSeriesData) {
        const ctx = document.getElementById('timeSeriesChart');
        if (!ctx || !timeSeriesData) return;

        if (this.state.charts.timeSeriesChart) {
            this.state.charts.timeSeriesChart.destroy();
        }

        this.showChartLoading('timeSeriesChart');

        // Separate historical and projected data
        const historicalData = timeSeriesData.historical || [];
        const projectedData = timeSeriesData.projected || [];
        const allDates = [...historicalData.map(d => d.date), ...projectedData.map(d => d.date)];

        setTimeout(() => {
            this.state.charts.timeSeriesChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: allDates,
                    datasets: [{
                        label: 'Historical ROI',
                        data: [
                            ...historicalData.map(d => (d.roi * 100).toFixed(2)),
                            ...new Array(projectedData.length).fill(null)
                        ],
                        borderColor: this.config.chartColors.primary,
                        backgroundColor: this.config.chartColors.primary + '20',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: this.config.chartColors.primary,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 10
                    }, {
                        label: 'Projected ROI',
                        data: [
                            ...new Array(historicalData.length).fill(null),
                            ...projectedData.map(d => (d.roi * 100).toFixed(2))
                        ],
                        borderColor: this.config.chartColors.success,
                        backgroundColor: this.config.chartColors.success + '15',
                        borderWidth: 3,
                        borderDash: [10, 5],
                        fill: false,
                        tension: 0.3,
                        pointBackgroundColor: this.config.chartColors.success,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        pointHoverRadius: 10
                    }, {
                        label: 'Historical Revenue',
                        data: [
                            ...historicalData.map(d => d.revenue / 1000), // Convert to thousands
                            ...new Array(projectedData.length).fill(null)
                        ],
                        borderColor: this.config.chartColors.info,
                        backgroundColor: this.config.chartColors.info + '10',
                        borderWidth: 2,
                        fill: false,
                        tension: 0.3,
                        pointBackgroundColor: this.config.chartColors.info,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 4,
                        pointHoverRadius: 8,
                        yAxisID: 'y1'
                    }, {
                        label: 'Projected Revenue',
                        data: [
                            ...new Array(historicalData.length).fill(null),
                            ...projectedData.map(d => d.revenue / 1000)
                        ],
                        borderColor: this.config.chartColors.warning,
                        backgroundColor: this.config.chartColors.warning + '10',
                        borderWidth: 2,
                        borderDash: [5, 5],
                        fill: false,
                        tension: 0.3,
                        pointBackgroundColor: this.config.chartColors.warning,
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 4,
                        pointHoverRadius: 8,
                        yAxisID: 'y1'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 2800,
                        easing: 'easeOutQuart',
                        onComplete: () => this.hideChartLoading('timeSeriesChart')
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Historical Performance & Future Projections',
                            font: { size: 16, weight: 'bold' },
                            color: '#1F2937',
                            padding: 20
                        },
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                padding: 25,
                                font: { size: 13, weight: '600' }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.9)',
                            titleColor: this.config.chartColors.primary,
                            bodyColor: '#ffffff',
                            borderColor: this.config.chartColors.primary,
                            borderWidth: 2,
                            cornerRadius: 12,
                            padding: 15,
                            callbacks: {
                                title: (context) => `Date: ${context[0].label}`,
                                label: (context) => {
                                    const value = parseFloat(context.parsed.y);
                                    if (context.dataset.label.includes('Revenue')) {
                                        return `${context.dataset.label}: ${this.formatCurrency(value * 1000)}`;
                                    } else {
                                        return `${context.dataset.label}: ${value.toFixed(2)}%`;
                                    }
                                },
                                afterBody: (context) => {
                                    const dataIndex = context[0].dataIndex;
                                    const isHistorical = dataIndex < historicalData.length;
                                    const dataPoint = isHistorical ?
                                        historicalData[dataIndex] :
                                        projectedData[dataIndex - historicalData.length];

                                    if (dataPoint) {
                                        return [
                                            '',
                                            `Type: ${isHistorical ? 'Historical' : 'Projected'}`,
                                            `Budget: ${this.formatCurrency(dataPoint.budget || 0)}`,
                                            `Clients: ${(dataPoint.clients || 0).toLocaleString()}`,
                                            `Confidence: ${((dataPoint.confidence || 0.8) * 100).toFixed(0)}%`
                                        ];
                                    }
                                    return [];
                                }
                            }
                        },
                        zoom: {
                            zoom: {
                                wheel: { enabled: true },
                                pinch: { enabled: true },
                                mode: 'x'
                            },
                            pan: {
                                enabled: true,
                                mode: 'x'
                            }
                        }
                    },
                    scales: {
                        x: {
                            type: 'time',
                            time: {
                                parser: 'YYYY-MM-DD',
                                tooltipFormat: 'MMM DD, YYYY',
                                displayFormats: {
                                    day: 'MMM DD',
                                    week: 'MMM DD',
                                    month: 'MMM YYYY'
                                }
                            },
                            title: {
                                display: true,
                                text: 'Time Period',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                display: true,
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        y: {
                            type: 'linear',
                            display: true,
                            position: 'left',
                            title: {
                                display: true,
                                text: 'ROI (%)',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            },
                            ticks: {
                                callback: function(value) {
                                    return value.toFixed(1) + '%';
                                }
                            }
                        },
                        y1: {
                            type: 'linear',
                            display: true,
                            position: 'right',
                            title: {
                                display: true,
                                text: 'Revenue (K$)',
                                font: { size: 14, weight: 'bold' },
                                color: '#374151'
                            },
                            grid: {
                                drawOnChartArea: false
                            },
                            ticks: {
                                callback: function(value) {
                                    return '$' + value.toFixed(0) + 'K';
                                }
                            }
                        }
                    }
                }
            });
        }, 700);
    },

    // ===== CHART UPDATE AND UTILITY FUNCTIONS =====

    // Update all charts with new data
    updateAllCharts(analysisData) {
        if (!analysisData) return;

        // Update ROI trend chart
        if (analysisData.elasticity_analysis) {
            this.createROITrendChart(analysisData.elasticity_analysis);
        }

        // Update segment comparison chart
        if (analysisData.segment_comparison) {
            this.createSegmentComparisonChart(analysisData.segment_comparison);
        }

        // Update budget allocation chart
        if (analysisData.budget_allocation) {
            this.createBudgetAllocationChart(analysisData.budget_allocation);
        }

        // Update time series chart
        if (analysisData.time_series) {
            this.createTimeSeriesChart(analysisData.time_series);
        }

        // Show charts section
        this.showChartsSection();
    },

    // Show charts section
    showChartsSection() {
        const chartsSection = document.getElementById('chartsSection');
        if (chartsSection) {
            chartsSection.style.display = 'block';
            chartsSection.classList.add('budget-fade-in');
        }

        // Hide chart placeholders
        document.querySelectorAll('.chart-placeholder-content').forEach(placeholder => {
            placeholder.style.display = 'none';
        });
    },

    // Export all charts as images
    async exportAllCharts() {
        const charts = this.state.charts;
        const exports = {};

        for (const [chartId, chart] of Object.entries(charts)) {
            if (chart && typeof chart.toBase64Image === 'function') {
                try {
                    exports[chartId] = chart.toBase64Image('image/png', 1.0);
                } catch (error) {
                    console.warn(`Failed to export chart ${chartId}:`, error);
                }
            }
        }

        return exports;
    },

    // Format metric labels
    formatMetricLabel(metric) {
        const labels = {
            roi: 'ROI (%)',
            response_rate: 'Response Rate (%)',
            revenue_per_client: 'Revenue per Client',
            conversion_rate: 'Conversion Rate (%)',
            cost_per_acquisition: 'Cost per Acquisition'
        };
        return labels[metric] || metric.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    },

    // Format segment labels
    formatSegmentLabel(segment) {
        return segment.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    },

    // Format allocation labels
    formatAllocationLabel(allocation) {
        return allocation.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    },

    // Reset all charts
    resetAllCharts() {
        Object.values(this.state.charts).forEach(chart => {
            if (chart) {
                chart.destroy();
            }
        });

        // Reset chart state
        this.state.charts = {
            roiTrendChart: null,
            segmentComparisonChart: null,
            budgetAllocationChart: null,
            timeSeriesChart: null
        };

        // Show placeholders again
        this.createChartPlaceholders();
    },

    // Show chart loading state
    showChartLoading(chartId) {
        const chartContainer = document.getElementById(chartId)?.closest('.chart-container');
        if (!chartContainer) return;

        let loadingElement = chartContainer.querySelector('.chart-loading');
        if (!loadingElement) {
            loadingElement = document.createElement('div');
            loadingElement.className = 'budget-chart-loading';
            loadingElement.innerHTML = `
                <div class="budget-chart-spinner"></div>
                <div class="budget-chart-loading-text">Generating chart...</div>
                <div class="budget-chart-loading-progress">
                    <div class="budget-chart-loading-bar"></div>
                </div>
            `;
            chartContainer.appendChild(loadingElement);
        }

        loadingElement.style.display = 'flex';
    },

    // Hide chart loading state
    hideChartLoading(chartId) {
        const chartContainer = document.getElementById(chartId)?.closest('.chart-container');
        if (!chartContainer) return;

        const loadingElement = chartContainer.querySelector('.budget-chart-loading');
        if (loadingElement) {
            loadingElement.style.display = 'none';
        }
    },

    // Show loading state
    showLoadingState(type) {
        this.state.isLoading = true;

        switch (type) {
            case 'form':
                this.showFormLoading();
                break;
            case 'prediction':
                this.showPredictionLoading();
                break;
            case 'export':
                this.showExportLoading();
                break;
        }
    },

    // Hide loading state
    hideLoadingState(type) {
        this.state.isLoading = false;

        switch (type) {
            case 'form':
                this.hideFormLoading();
                break;
            case 'prediction':
                this.hidePredictionLoading();
                break;
            case 'export':
                this.hideExportLoading();
                break;
        }
    },

    // Show form loading
    showFormLoading() {
        const submitBtn = document.getElementById('analyzeBtn');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.classList.add('budget-btn-loading');

            const btnText = submitBtn.querySelector('.btn-text');
            const btnLoading = submitBtn.querySelector('.btn-loading');

            if (btnText) btnText.style.display = 'none';
            if (btnLoading) btnLoading.style.display = 'inline-flex';
        }
    },

    // Hide form loading
    hideFormLoading() {
        const submitBtn = document.getElementById('analyzeBtn');
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.classList.remove('budget-btn-loading');

            const btnText = submitBtn.querySelector('.btn-text');
            const btnLoading = submitBtn.querySelector('.btn-loading');

            if (btnText) btnText.style.display = 'inline-flex';
            if (btnLoading) btnLoading.style.display = 'none';
        }
    },

    // Show prediction loading
    showPredictionLoading() {
        const predictionCards = document.querySelectorAll('.prediction-card');
        predictionCards.forEach(card => {
            card.classList.add('budget-component-loading');
        });
    },

    // Hide prediction loading
    hidePredictionLoading() {
        const predictionCards = document.querySelectorAll('.prediction-card');
        predictionCards.forEach(card => {
            card.classList.remove('budget-component-loading');
        });
    },

    // Show progress indicator
    showProgressIndicator() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = 'flex';
            overlay.classList.add('budget-fade-in');

            // Animate progress bar
            const progressBar = document.getElementById('progressBar');
            if (progressBar) {
                progressBar.style.width = '0%';
                setTimeout(() => {
                    progressBar.style.width = '30%';
                }, 100);
                setTimeout(() => {
                    progressBar.style.width = '60%';
                }, 1000);
                setTimeout(() => {
                    progressBar.style.width = '90%';
                }, 2000);
            }
        }
    },

    // Hide progress indicator
    hideProgressIndicator() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            const progressBar = document.getElementById('progressBar');
            if (progressBar) {
                progressBar.style.width = '100%';
            }

            setTimeout(() => {
                overlay.style.display = 'none';
                overlay.classList.remove('budget-fade-in');
            }, 300);
        }
    },

    // Test API endpoint
    async testApiEndpoint(e) {
        e.preventDefault();

        const testBtn = e.target;
        const originalText = testBtn.innerHTML;

        try {
            testBtn.disabled = true;
            testBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Testing...';

            const testData = {
                city: 'New York',
                sector: 'Technology',
                campaign_type: 'Email',
                budget_allocation_percentage: 25.0
            };

            const result = await this.callPredictionAPI(testData);

            if (result) {
                this.showSuccess('API test successful! Connection established.');
                this.updateTestResults(result);
            } else {
                throw new Error('No data returned from API');
            }

        } catch (error) {
            console.error('API test error:', error);
            this.showError(`API test failed: ${error.message}`);
        } finally {
            testBtn.disabled = false;
            testBtn.innerHTML = originalText;
        }
    },

    // Update test results display
    updateTestResults(result) {
        const testResults = document.getElementById('testResults');
        if (!testResults) return;

        testResults.innerHTML = `
            <div class="test-result-item">
                <strong>ROI:</strong> ${(result.roi * 100).toFixed(2)}%
            </div>
            <div class="test-result-item">
                <strong>Response Rate:</strong> ${(result.response_rate * 100).toFixed(2)}%
            </div>
            <div class="test-result-item">
                <strong>Revenue:</strong> $${result.revenue_generated?.toLocaleString() || 'N/A'}
            </div>
            <div class="test-result-item">
                <strong>Status:</strong> <span class="text-success">✓ Connected</span>
            </div>
        `;

        testResults.classList.add('budget-fade-in');
    },

    // Export functionality
    async exportResults(e) {
        e.preventDefault();

        if (!this.state.currentPrediction) {
            this.showError('No analysis results to export. Please run an analysis first.');
            return;
        }

        try {
            this.showLoadingState('export');

            const exportData = await this.prepareExportData();
            const blob = new Blob([JSON.stringify(exportData, null, 2)], {
                type: 'application/json'
            });

            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `comprehensive-budget-elasticity-analysis-${new Date().toISOString().split('T')[0]}.json`;

            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            URL.revokeObjectURL(url);

            this.showSuccess(`Analysis results exported successfully! Included ${Object.keys(exportData.charts).length} charts.`);

        } catch (error) {
            console.error('Export error:', error);
            this.showError(`Export failed: ${error.message}`);
        } finally {
            this.hideLoadingState('export');
        }
    },

    // Prepare export data
    async prepareExportData() {
        const formData = this.getFormData();
        const chartExports = await this.exportAllCharts();

        return {
            metadata: {
                exportDate: new Date().toISOString(),
                version: '2.0',
                type: 'comprehensive-budget-elasticity-analysis',
                chartCount: Object.keys(chartExports).length
            },
            parameters: formData,
            predictions: this.state.currentPrediction,
            charts: {
                // Legacy chart for backward compatibility
                elasticity: this.state.charts.elasticity ?
                    this.state.charts.elasticity.toBase64Image() : null,
                // New comprehensive charts
                ...chartExports
            },
            analysis: {
                timestamp: new Date().toISOString(),
                userAgent: navigator.userAgent,
                screenResolution: `${screen.width}x${screen.height}`,
                chartDimensions: this.getChartDimensions()
            }
        };
    },

    // Get chart dimensions for export metadata
    getChartDimensions() {
        const dimensions = {};
        Object.keys(this.state.charts).forEach(chartId => {
            const canvas = document.getElementById(chartId);
            if (canvas) {
                dimensions[chartId] = {
                    width: canvas.width,
                    height: canvas.height,
                    displayWidth: canvas.style.width,
                    displayHeight: canvas.style.height
                };
            }
        });
        return dimensions;
    },

    // Download chart as image
    downloadChart(e) {
        e.preventDefault();

        const chart = this.state.charts.elasticity;
        if (!chart) {
            this.showError('No chart available to download.');
            return;
        }

        try {
            const link = document.createElement('a');
            link.download = `budget-elasticity-chart-${new Date().toISOString().split('T')[0]}.png`;
            link.href = chart.toBase64Image('image/png', 1.0);

            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            this.showSuccess('Chart downloaded successfully!');

        } catch (error) {
            console.error('Chart download error:', error);
            this.showError(`Chart download failed: ${error.message}`);
        }
    },

    // Toggle fullscreen chart
    toggleFullscreenChart(e) {
        e.preventDefault();

        const chartContainer = document.querySelector('.chart-container');
        if (!chartContainer) return;

        if (!document.fullscreenElement) {
            chartContainer.requestFullscreen().catch(err => {
                console.error('Fullscreen error:', err);
                this.showError('Fullscreen mode not supported.');
            });
        } else {
            document.exitFullscreen();
        }
    },

    // Reset form
    resetForm(e) {
        e.preventDefault();

        const form = document.getElementById('budgetForm');
        if (!form) return;

        // Reset form fields
        form.reset();

        // Reset sliders
        this.initializeSliders();

        // Clear validation
        const inputs = form.querySelectorAll('input, select');
        inputs.forEach(input => {
            this.clearFieldError(input);
            input.classList.remove('is-valid', 'is-invalid');
        });

        // Clear predictions
        this.state.currentPrediction = null;

        // Clear cache
        this.cache.clear();

        // Reset all charts
        this.resetAllCharts();

        // Hide results
        const resultsSection = document.getElementById('resultsSection');
        if (resultsSection) {
            resultsSection.style.display = 'none';
        }

        // Hide charts section
        const chartsSection = document.getElementById('chartsSection');
        if (chartsSection) {
            chartsSection.style.display = 'none';
        }

        // Show empty state
        const emptyState = document.querySelector('.empty-state');
        if (emptyState) {
            emptyState.style.display = 'block';
        }

        this.showSuccess('Form and charts reset successfully!');
    },

    // Bind real-time updates
    bindRealtimeUpdates() {
        // Listen for dropdown changes
        const dropdowns = ['city', 'sector', 'campaign_type'];
        dropdowns.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.addEventListener('change', () => {
                    this.debouncedPredictionUpdate();
                });
            }
        });

        // Listen for budget allocation percentage changes
        const allocationInput = document.getElementById('budget_allocation_percentage');
        const allocationSlider = document.getElementById('allocation_slider');

        if (allocationInput) {
            allocationInput.addEventListener('input', (e) => {
                const value = parseFloat(e.target.value);
                if (allocationSlider && !isNaN(value)) {
                    allocationSlider.value = value;
                }
                this.debouncedPredictionUpdate();
            });
        }

        if (allocationSlider) {
            allocationSlider.addEventListener('input', (e) => {
                const value = parseFloat(e.target.value);
                if (allocationInput && !isNaN(value)) {
                    allocationInput.value = value;
                }
                this.debouncedPredictionUpdate();
            });
        }

        // Listen for time period changes
        const timePeriod = document.getElementById('time_period');
        if (timePeriod) {
            timePeriod.addEventListener('change', () => {
                this.debouncedPredictionUpdate();
            });
        }
    },



    // Initialize tooltips
    initializeTooltips() {
        // Initialize Bootstrap tooltips if available
        if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
            const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
            tooltipTriggerList.map(function (tooltipTriggerEl) {
                return new bootstrap.Tooltip(tooltipTriggerEl);
            });
        }

        // Custom tooltip implementation for budget-specific elements
        const customTooltips = document.querySelectorAll('[data-tooltip]');
        customTooltips.forEach(element => {
            this.initializeCustomTooltip(element);
        });
    },

    // Initialize custom tooltip
    initializeCustomTooltip(element) {
        let tooltip = null;

        element.addEventListener('mouseenter', (e) => {
            const text = element.getAttribute('data-tooltip');
            if (!text) return;

            tooltip = document.createElement('div');
            tooltip.className = 'budget-chart-tooltip show';
            tooltip.textContent = text;
            document.body.appendChild(tooltip);

            const rect = element.getBoundingClientRect();
            tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
            tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
        });

        element.addEventListener('mouseleave', () => {
            if (tooltip) {
                tooltip.remove();
                tooltip = null;
            }
        });
    },

    // Load initial data
    async loadInitialData() {
        try {
            // Load any initial configuration or data
            console.log('Loading initial data...');

            // Check if there's cached data
            const cachedData = localStorage.getItem('budget_elasticity_cache');
            if (cachedData) {
                try {
                    const parsed = JSON.parse(cachedData);
                    if (parsed.timestamp && Date.now() - parsed.timestamp < 300000) { // 5 minutes
                        this.cache = new Map(parsed.data);
                        console.log('Loaded cached data');
                    }
                } catch (e) {
                    console.warn('Failed to parse cached data:', e);
                }
            }

        } catch (error) {
            console.error('Failed to load initial data:', error);
        }
    },

    // Save cache to localStorage
    saveCache() {
        try {
            const cacheData = {
                timestamp: Date.now(),
                data: Array.from(this.cache.entries())
            };
            localStorage.setItem('budget_elasticity_cache', JSON.stringify(cacheData));
        } catch (error) {
            console.warn('Failed to save cache:', error);
        }
    },

    // Show success notification
    showSuccess(message) {
        this.showNotification(message, 'success');
    },

    // Show error notification
    showError(message) {
        this.showNotification(message, 'error');
    },

    // Show info notification
    showInfo(message) {
        this.showNotification(message, 'info');
    },

    // Show notification (using existing main.js function if available)
    showNotification(message, type = 'info') {
        // Use existing notification function if available
        if (typeof showNotification === 'function') {
            showNotification(message, type);
            return;
        }

        // Fallback notification implementation
        const notification = document.createElement('div');
        notification.className = `budget-notification budget-notification-${type}`;
        notification.innerHTML = `
            <div class="budget-notification-content">
                <i class="fas ${this.getNotificationIcon(type)}"></i>
                <span>${message}</span>
            </div>
            <button class="budget-notification-close">
                <i class="fas fa-times"></i>
            </button>
        `;

        // Style the notification
        Object.assign(notification.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            background: this.getNotificationColor(type),
            color: 'white',
            padding: '1rem 1.5rem',
            borderRadius: '8px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            zIndex: '3000',
            display: 'flex',
            alignItems: 'center',
            gap: '1rem',
            maxWidth: '400px',
            animation: 'slideInRight 0.3s ease'
        });

        document.body.appendChild(notification);

        // Close button functionality
        const closeBtn = notification.querySelector('.budget-notification-close');
        closeBtn.addEventListener('click', () => {
            notification.remove();
        });

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    },

    // Get notification icon
    getNotificationIcon(type) {
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        return icons[type] || icons.info;
    },

    // Get notification color
    getNotificationColor(type) {
        const colors = {
            success: '#4CAF50',
            error: '#f44336',
            warning: '#ff9800',
            info: '#2196F3'
        };
        return colors[type] || colors.info;
    },

    // Show export loading
    showExportLoading() {
        const exportBtn = document.getElementById('exportBtn');
        if (exportBtn) {
            exportBtn.disabled = true;
            exportBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Exporting...';
        }
    },

    // Hide export loading
    hideExportLoading() {
        const exportBtn = document.getElementById('exportBtn');
        if (exportBtn) {
            exportBtn.disabled = false;
            exportBtn.innerHTML = '<i class="fas fa-download"></i> Export Results';
        }
    },

    // Utility: Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Utility: Format currency
    formatCurrency(value) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(value);
    },

    // Utility: Format percentage
    formatPercentage(value) {
        return `${(value * 100).toFixed(2)}%`;
    },

    // Utility: Format number
    formatNumber(value) {
        return new Intl.NumberFormat('en-US').format(value);
    },

    // Cleanup function
    cleanup() {
        // Clear timers
        Object.values(this.state.debounceTimers).forEach(timer => {
            clearTimeout(timer);
        });

        // Destroy charts
        Object.values(this.state.charts).forEach(chart => {
            if (chart) {
                chart.destroy();
            }
        });

        // Save cache
        this.saveCache();

        console.log('Budget Elasticity module cleaned up');
    },

    // ==========================================
    // ADVANCED UI/UX FUNCTIONALITY
    // ==========================================

    // Tour System
    initializeTourSystem() {
        const startTourBtn = document.getElementById('startTourBtn');
        const tourOverlay = document.getElementById('tourOverlay');
        const tourCloseBtn = document.getElementById('tourCloseBtn');
        const tourSkipBtn = document.getElementById('tourSkipBtn');
        const tourPrevBtn = document.getElementById('tourPrevBtn');
        const tourNextBtn = document.getElementById('tourNextBtn');

        if (startTourBtn) {
            startTourBtn.addEventListener('click', () => this.startTour());
        }

        if (tourCloseBtn) {
            tourCloseBtn.addEventListener('click', () => this.endTour());
        }

        if (tourSkipBtn) {
            tourSkipBtn.addEventListener('click', () => this.endTour());
        }

        if (tourPrevBtn) {
            tourPrevBtn.addEventListener('click', () => this.previousTourStep());
        }

        if (tourNextBtn) {
            tourNextBtn.addEventListener('click', () => this.nextTourStep());
        }
    },

    startTour() {
        this.state.tourActive = true;
        this.state.tourStep = 0;
        const tourOverlay = document.getElementById('tourOverlay');
        if (tourOverlay) {
            tourOverlay.style.display = 'block';
            setTimeout(() => tourOverlay.classList.add('active'), 10);
        }
        this.showTourStep(0);
        this.trackEvent('tour_started');
    },

    endTour() {
        this.state.tourActive = false;
        const tourOverlay = document.getElementById('tourOverlay');
        if (tourOverlay) {
            tourOverlay.classList.remove('active');
            setTimeout(() => tourOverlay.style.display = 'none', 300);
        }
        this.preferences.tourCompleted = true;
        this.saveUserPreferences();
        this.trackEvent('tour_completed', { step: this.state.tourStep });
    },

    showTourStep(stepIndex) {
        if (stepIndex < 0 || stepIndex >= this.tourSteps.length) return;

        const step = this.tourSteps[stepIndex];
        const target = document.querySelector(step.target);

        if (!target) {
            this.nextTourStep();
            return;
        }

        // Update tour content
        const tourTitle = document.getElementById('tourTitle');
        const tourDescription = document.getElementById('tourDescription');
        const tourStepCounter = document.getElementById('tourStepCounter');
        const tourProgressFill = document.getElementById('tourProgressFill');
        const tourPrevBtn = document.getElementById('tourPrevBtn');
        const tourNextBtn = document.getElementById('tourNextBtn');

        if (tourTitle) tourTitle.textContent = step.title;
        if (tourDescription) tourDescription.textContent = step.description;
        if (tourStepCounter) tourStepCounter.textContent = `${stepIndex + 1} of ${this.tourSteps.length}`;
        if (tourProgressFill) {
            const progress = ((stepIndex + 1) / this.tourSteps.length) * 100;
            tourProgressFill.style.width = `${progress}%`;
        }

        // Show/hide navigation buttons
        if (tourPrevBtn) {
            tourPrevBtn.style.display = stepIndex > 0 ? 'inline-block' : 'none';
        }
        if (tourNextBtn) {
            tourNextBtn.textContent = stepIndex === this.tourSteps.length - 1 ? 'Finish' : 'Next';
        }

        // Position spotlight and tooltip
        this.positionTourElements(target, step.position);

        // Scroll target into view
        target.scrollIntoView({ behavior: 'smooth', block: 'center' });
    },

    positionTourElements(target, position) {
        const spotlight = document.getElementById('tourSpotlight');
        const tooltip = document.getElementById('tourTooltip');

        if (!spotlight || !tooltip) return;

        const rect = target.getBoundingClientRect();
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const scrollLeft = window.pageXOffset || document.documentElement.scrollLeft;

        // Position spotlight
        spotlight.style.left = `${rect.left + scrollLeft - 10}px`;
        spotlight.style.top = `${rect.top + scrollTop - 10}px`;
        spotlight.style.width = `${rect.width + 20}px`;
        spotlight.style.height = `${rect.height + 20}px`;

        // Position tooltip
        let tooltipLeft, tooltipTop;

        switch (position) {
            case 'top':
                tooltipLeft = rect.left + scrollLeft + (rect.width / 2) - 200;
                tooltipTop = rect.top + scrollTop - 150;
                break;
            case 'bottom':
                tooltipLeft = rect.left + scrollLeft + (rect.width / 2) - 200;
                tooltipTop = rect.bottom + scrollTop + 20;
                break;
            case 'left':
                tooltipLeft = rect.left + scrollLeft - 420;
                tooltipTop = rect.top + scrollTop + (rect.height / 2) - 75;
                break;
            case 'right':
                tooltipLeft = rect.right + scrollLeft + 20;
                tooltipTop = rect.top + scrollTop + (rect.height / 2) - 75;
                break;
            default:
                tooltipLeft = rect.left + scrollLeft + (rect.width / 2) - 200;
                tooltipTop = rect.bottom + scrollTop + 20;
        }

        // Ensure tooltip stays within viewport
        tooltipLeft = Math.max(20, Math.min(tooltipLeft, window.innerWidth - 420));
        tooltipTop = Math.max(20, tooltipTop);

        tooltip.style.left = `${tooltipLeft}px`;
        tooltip.style.top = `${tooltipTop}px`;
    },

    nextTourStep() {
        if (this.state.tourStep < this.tourSteps.length - 1) {
            this.state.tourStep++;
            this.showTourStep(this.state.tourStep);
        } else {
            this.endTour();
        }
    },

    previousTourStep() {
        if (this.state.tourStep > 0) {
            this.state.tourStep--;
            this.showTourStep(this.state.tourStep);
        }
    },

    // Comparison Mode
    initializeComparisonMode() {
        const comparisonModeBtn = document.getElementById('comparisonModeBtn');
        const comparisonPanel = document.getElementById('comparisonPanel');
        const closeComparisonBtn = document.getElementById('closeComparisonBtn');
        const addScenarioBtn = document.getElementById('addScenarioBtn');

        if (comparisonModeBtn) {
            comparisonModeBtn.addEventListener('click', () => this.toggleComparisonMode());
        }

        if (closeComparisonBtn) {
            closeComparisonBtn.addEventListener('click', () => this.toggleComparisonMode());
        }

        if (addScenarioBtn) {
            addScenarioBtn.addEventListener('click', () => this.addComparisonScenario());
        }
    },

    toggleComparisonMode() {
        this.state.comparisonMode = !this.state.comparisonMode;
        const comparisonPanel = document.getElementById('comparisonPanel');
        const comparisonModeBtn = document.getElementById('comparisonModeBtn');

        if (comparisonPanel) {
            if (this.state.comparisonMode) {
                comparisonPanel.style.display = 'block';
                setTimeout(() => comparisonPanel.classList.add('active'), 10);
                this.initializeComparisonScenario();
            } else {
                comparisonPanel.classList.remove('active');
                setTimeout(() => comparisonPanel.style.display = 'none', 300);
            }
        }

        if (comparisonModeBtn) {
            comparisonModeBtn.classList.toggle('active', this.state.comparisonMode);
        }

        this.trackEvent('comparison_mode_toggled', { active: this.state.comparisonMode });
    },

    // Search System
    initializeSearchSystem() {
        const globalSearch = document.getElementById('globalSearch');
        const searchBtn = document.getElementById('searchBtn');
        const searchSuggestions = document.getElementById('searchSuggestions');

        if (globalSearch) {
            globalSearch.addEventListener('input', this.debounce((e) => {
                this.handleSearch(e.target.value);
            }, 300));

            globalSearch.addEventListener('focus', () => {
                if (searchSuggestions) {
                    searchSuggestions.style.display = 'block';
                }
            });

            globalSearch.addEventListener('blur', () => {
                setTimeout(() => {
                    if (searchSuggestions) {
                        searchSuggestions.style.display = 'none';
                    }
                }, 200);
            });
        }

        if (searchBtn) {
            searchBtn.addEventListener('click', () => {
                const query = globalSearch ? globalSearch.value : '';
                this.performSearch(query);
            });
        }
    },

    handleSearch(query) {
        this.state.searchQuery = query;

        if (query.length < 2) {
            this.clearSearchResults();
            return;
        }

        // Perform search across different data types
        const results = this.performGlobalSearch(query);
        this.displaySearchSuggestions(results);
    },

    performGlobalSearch(query) {
        const results = {
            scenarios: [],
            predictions: [],
            insights: []
        };

        // Search scenarios
        this.state.scenarios.forEach((scenario, id) => {
            if (scenario.name.toLowerCase().includes(query.toLowerCase()) ||
                JSON.stringify(scenario.data).toLowerCase().includes(query.toLowerCase())) {
                results.scenarios.push({
                    id,
                    type: 'scenario',
                    title: scenario.name,
                    description: `Created ${scenario.createdAt.toLocaleDateString()}`
                });
            }
        });

        // Search cached predictions
        this.cache.forEach((data, key) => {
            if (key.includes('predict') && JSON.stringify(data).toLowerCase().includes(query.toLowerCase())) {
                results.predictions.push({
                    id: key,
                    type: 'prediction',
                    title: 'Prediction Result',
                    description: `ROI: ${data.roi || 'N/A'}, Response Rate: ${data.response_rate || 'N/A'}`
                });
            }
        });

        return results;
    },

    displaySearchSuggestions(results) {
        const searchSuggestions = document.getElementById('searchSuggestions');
        if (!searchSuggestions) return;

        let html = '';

        Object.keys(results).forEach(category => {
            if (results[category].length > 0) {
                html += `<div class="suggestion-category">
                    <h6>${category.charAt(0).toUpperCase() + category.slice(1)}</h6>`;

                results[category].slice(0, 5).forEach(item => {
                    html += `<div class="suggestion-item" data-type="${item.type}" data-id="${item.id}">
                        <div class="suggestion-title">${item.title}</div>
                        <div class="suggestion-description">${item.description}</div>
                    </div>`;
                });

                html += '</div>';
            }
        });

        if (html === '') {
            html = '<div class="no-suggestions">No results found</div>';
        }

        searchSuggestions.innerHTML = html;

        // Add click handlers to suggestions
        searchSuggestions.querySelectorAll('.suggestion-item').forEach(item => {
            item.addEventListener('click', () => {
                this.selectSearchResult(item.dataset.type, item.dataset.id);
            });
        });
    },

    // Undo/Redo System
    initializeUndoRedo() {
        const undoBtn = document.getElementById('undoBtn');
        const redoBtn = document.getElementById('redoBtn');

        if (undoBtn) {
            undoBtn.addEventListener('click', () => this.undo());
        }

        if (redoBtn) {
            redoBtn.addEventListener('click', () => this.redo());
        }

        // Save initial state
        this.saveToHistory('initial_state', this.getCurrentState());
    },

    saveToHistory(action, data) {
        // Remove any history after current index
        this.state.history = this.state.history.slice(0, this.state.historyIndex + 1);

        // Add new state
        this.state.history.push({
            action,
            data: JSON.parse(JSON.stringify(data)),
            timestamp: Date.now()
        });

        // Limit history size
        if (this.state.history.length > this.state.maxHistorySize) {
            this.state.history.shift();
        } else {
            this.state.historyIndex++;
        }

        this.updateUndoRedoButtons();
    },

    undo() {
        if (this.state.historyIndex > 0) {
            this.state.historyIndex--;
            const historyItem = this.state.history[this.state.historyIndex];
            this.restoreState(historyItem.data);
            this.updateUndoRedoButtons();
            this.trackEvent('undo_action', { action: historyItem.action });
        }
    },

    redo() {
        if (this.state.historyIndex < this.state.history.length - 1) {
            this.state.historyIndex++;
            const historyItem = this.state.history[this.state.historyIndex];
            this.restoreState(historyItem.data);
            this.updateUndoRedoButtons();
            this.trackEvent('redo_action', { action: historyItem.action });
        }
    },

    updateUndoRedoButtons() {
        const undoBtn = document.getElementById('undoBtn');
        const redoBtn = document.getElementById('redoBtn');

        if (undoBtn) {
            undoBtn.disabled = this.state.historyIndex <= 0;
        }

        if (redoBtn) {
            redoBtn.disabled = this.state.historyIndex >= this.state.history.length - 1;
        }
    },

    getCurrentState() {
        return {
            formData: this.getCurrentFormData(),
            scenarios: Array.from(this.state.scenarios.entries()),
            comparisonMode: this.state.comparisonMode,
            preferences: { ...this.preferences }
        };
    },

    restoreState(state) {
        // Restore form data
        if (state.formData) {
            this.setFormData(state.formData);
        }

        // Restore scenarios
        if (state.scenarios) {
            this.state.scenarios = new Map(state.scenarios);
            this.renderComparisonTabs();
        }

        // Restore comparison mode
        if (state.comparisonMode !== this.state.comparisonMode) {
            this.toggleComparisonMode();
        }

        // Restore preferences
        if (state.preferences) {
            this.preferences = { ...state.preferences };
            this.applyUserPreferences();
        }
    },

    // Advanced Keyboard Shortcuts
    setupAdvancedKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Only handle shortcuts when not in input fields
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
                return;
            }

            if (e.ctrlKey || e.metaKey) {
                switch (e.key) {
                    case 'h':
                        e.preventDefault();
                        this.toggleHelpPanel();
                        break;
                    case 't':
                        e.preventDefault();
                        this.startTour();
                        break;
                    case '/':
                        e.preventDefault();
                        this.focusSearch();
                        break;
                    case 'Enter':
                        e.preventDefault();
                        this.runAnalysis();
                        break;
                    case 'r':
                        e.preventDefault();
                        this.resetForm();
                        break;
                    case 's':
                        e.preventDefault();
                        this.saveCurrentScenario();
                        break;
                    case 'c':
                        e.preventDefault();
                        this.toggleComparisonMode();
                        break;
                    case 'n':
                        e.preventDefault();
                        this.createNewScenario();
                        break;
                    case 'd':
                        e.preventDefault();
                        this.duplicateCurrentScenario();
                        break;
                    case 'e':
                        e.preventDefault();
                        this.exportResults();
                        break;
                    case 'p':
                        e.preventDefault();
                        this.printReport();
                        break;
                    case 'z':
                        e.preventDefault();
                        if (e.shiftKey) {
                            this.redo();
                        } else {
                            this.undo();
                        }
                        break;
                }
            }

            // ESC key handling
            if (e.key === 'Escape') {
                this.handleEscapeKey();
            }
        });

        // Show keyboard shortcuts modal
        const keyboardShortcutsBtn = document.getElementById('keyboardShortcutsBtn');
        if (keyboardShortcutsBtn) {
            keyboardShortcutsBtn.addEventListener('click', () => {
                $('#keyboardShortcutsModal').modal('show');
            });
        }
    },

    handleEscapeKey() {
        // Close any open modals or panels
        if (this.state.tourActive) {
            this.endTour();
        } else if (this.state.comparisonMode) {
            this.toggleComparisonMode();
        } else if (this.state.helpVisible) {
            this.toggleHelpPanel();
        } else if (this.state.customizationMode) {
            this.toggleCustomizationPanel();
        }
    },

    // Auto-save System
    initializeAutoSave() {
        if (!this.preferences.autoSave) return;

        // Auto-save form data every 30 seconds
        setInterval(() => {
            if (this.hasFormChanged()) {
                this.autoSaveFormData();
            }
        }, 30000);

        // Auto-save on form changes (debounced)
        const form = document.getElementById('budgetForm');
        if (form) {
            const inputs = form.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                input.addEventListener('change', this.debounce(() => {
                    this.autoSaveFormData();
                }, 2000));
            });
        }
    },

    autoSaveFormData() {
        const formData = this.getCurrentFormData();
        localStorage.setItem('budget_elasticity_autosave', JSON.stringify({
            data: formData,
            timestamp: Date.now()
        }));

        this.showAutoSaveIndicator();
    },

    showAutoSaveIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'auto-save-indicator';
        indicator.innerHTML = '<i class="fas fa-check"></i> Auto-saved';
        document.body.appendChild(indicator);

        setTimeout(() => {
            indicator.classList.add('show');
        }, 10);

        setTimeout(() => {
            indicator.classList.remove('show');
            setTimeout(() => {
                document.body.removeChild(indicator);
            }, 300);
        }, 2000);
    },

    // Accessibility Features
    initializeAccessibility() {
        // Add ARIA labels and descriptions
        this.enhanceAccessibility();

        // Focus management
        this.setupFocusManagement();

        // Screen reader announcements
        this.setupScreenReaderSupport();

        // High contrast mode detection
        this.detectHighContrastMode();
    },

    enhanceAccessibility() {
        // Add missing ARIA labels
        const elements = document.querySelectorAll('[data-toggle="tooltip"]');
        elements.forEach(el => {
            if (!el.getAttribute('aria-label')) {
                el.setAttribute('aria-label', el.getAttribute('title') || '');
            }
        });

        // Add role attributes to interactive elements
        const buttons = document.querySelectorAll('.btn:not([role])');
        buttons.forEach(btn => {
            btn.setAttribute('role', 'button');
        });

        // Add aria-expanded to collapsible elements
        const collapsibles = document.querySelectorAll('[data-toggle="collapse"]');
        collapsibles.forEach(el => {
            el.setAttribute('aria-expanded', 'false');
        });
    },

    setupFocusManagement() {
        // Trap focus in modals
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            modal.addEventListener('shown.bs.modal', () => {
                const firstFocusable = modal.querySelector('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
                if (firstFocusable) {
                    firstFocusable.focus();
                }
            });
        });

        // Focus management for tour
        document.addEventListener('keydown', (e) => {
            if (this.state.tourActive && e.key === 'Tab') {
                this.manageTourFocus(e);
            }
        });
    },

    setupScreenReaderSupport() {
        // Create live region for announcements
        const liveRegion = document.createElement('div');
        liveRegion.id = 'sr-live-region';
        liveRegion.setAttribute('aria-live', 'polite');
        liveRegion.setAttribute('aria-atomic', 'true');
        liveRegion.style.position = 'absolute';
        liveRegion.style.left = '-10000px';
        liveRegion.style.width = '1px';
        liveRegion.style.height = '1px';
        liveRegion.style.overflow = 'hidden';
        document.body.appendChild(liveRegion);
    },

    announceToScreenReader(message) {
        const liveRegion = document.getElementById('sr-live-region');
        if (liveRegion) {
            liveRegion.textContent = message;
        }
    },

    // User Preferences Management
    loadUserPreferences() {
        const saved = localStorage.getItem('budget_elasticity_preferences');
        if (saved) {
            try {
                const preferences = JSON.parse(saved);
                this.preferences = { ...this.preferences, ...preferences };
                this.applyUserPreferences();
            } catch (e) {
                console.warn('Failed to load user preferences:', e);
            }
        }
    },

    saveUserPreferences() {
        localStorage.setItem('budget_elasticity_preferences', JSON.stringify(this.preferences));
    },

    applyUserPreferences() {
        // Apply theme
        document.body.className = document.body.className.replace(/theme-\w+/g, '');
        document.body.classList.add(`theme-${this.preferences.theme}`);

        // Apply dashboard layout
        const dashboard = document.getElementById('kpiDashboard');
        if (dashboard) {
            dashboard.className = dashboard.className.replace(/layout-\w+/g, '');
            dashboard.classList.add(`layout-${this.preferences.dashboardLayout}`);
        }

        // Apply widget visibility
        Object.keys(this.preferences.widgetVisibility).forEach(widget => {
            const element = document.getElementById(widget);
            if (element) {
                element.style.display = this.preferences.widgetVisibility[widget] ? 'block' : 'none';
            }
        });
    },

    // Welcome Message for New Users
    showWelcomeMessage() {
        const welcomeModal = document.createElement('div');
        welcomeModal.className = 'modal fade';
        welcomeModal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-star"></i>
                            Welcome to Budget Elasticity Analysis
                        </h5>
                    </div>
                    <div class="modal-body">
                        <div class="welcome-content">
                            <div class="welcome-icon">
                                <i class="fas fa-chart-line"></i>
                            </div>
                            <h6>Get Started with AI-Powered Budget Optimization</h6>
                            <p>This powerful tool helps you optimize marketing budget allocation using advanced machine learning models. Here's what you can do:</p>
                            <ul class="welcome-features">
                                <li><i class="fas fa-check"></i> Analyze budget elasticity across different scenarios</li>
                                <li><i class="fas fa-check"></i> Compare multiple budget allocations side-by-side</li>
                                <li><i class="fas fa-check"></i> Get AI-powered ROI predictions and insights</li>
                                <li><i class="fas fa-check"></i> Export detailed reports and visualizations</li>
                            </ul>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-outline-secondary" data-dismiss="modal">
                            Skip for Now
                        </button>
                        <button type="button" class="btn btn-primary" id="startWelcomeTour">
                            <i class="fas fa-play"></i>
                            Take the Tour
                        </button>
                    </div>
                </div>
            </div>
        `;

        document.body.appendChild(welcomeModal);
        $(welcomeModal).modal('show');

        // Handle tour start
        welcomeModal.querySelector('#startWelcomeTour').addEventListener('click', () => {
            $(welcomeModal).modal('hide');
            setTimeout(() => {
                this.startTour();
                document.body.removeChild(welcomeModal);
            }, 300);
        });

        // Cleanup on close
        $(welcomeModal).on('hidden.bs.modal', () => {
            document.body.removeChild(welcomeModal);
        });
    },

    // Component Creation Methods for Drag-and-Drop
    createBudgetSliderComponent() {
        const component = document.createElement('div');
        component.className = 'scenario-component budget-slider-component';
        component.innerHTML = `
            <div class="component-header">
                <h6><i class="fas fa-sliders-h"></i> Budget Slider</h6>
                <button class="btn btn-sm btn-outline-danger component-remove">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="component-content">
                <label class="form-label">Budget Amount</label>
                <input type="range" class="form-range" min="1000" max="100000" value="50000">
                <div class="range-value">$50,000</div>
            </div>
        `;
        return component;
    },

    createTargetSelectorComponent() {
        const component = document.createElement('div');
        component.className = 'scenario-component target-selector-component';
        component.innerHTML = `
            <div class="component-header">
                <h6><i class="fas fa-bullseye"></i> Target Selector</h6>
                <button class="btn btn-sm btn-outline-danger component-remove">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="component-content">
                <label class="form-label">Target Audience</label>
                <select class="form-select">
                    <option value="all">All Audiences</option>
                    <option value="young-adults">Young Adults (18-34)</option>
                    <option value="professionals">Professionals (25-45)</option>
                    <option value="seniors">Seniors (55+)</option>
                </select>
            </div>
        `;
        return component;
    },

    createKpiCardComponent() {
        const component = document.createElement('div');
        component.className = 'scenario-component kpi-card-component';
        component.innerHTML = `
            <div class="component-header">
                <h6><i class="fas fa-chart-bar"></i> KPI Card</h6>
                <button class="btn btn-sm btn-outline-danger component-remove">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="component-content">
                <div class="kpi-preview">
                    <div class="kpi-icon">
                        <i class="fas fa-dollar-sign"></i>
                    </div>
                    <div class="kpi-content">
                        <div class="kpi-title">ROI</div>
                        <div class="kpi-value">245%</div>
                        <div class="kpi-subtitle">vs last period</div>
                    </div>
                </div>
            </div>
        `;
        return component;
    },

    createChartWidgetComponent() {
        const component = document.createElement('div');
        component.className = 'scenario-component chart-widget-component';
        component.innerHTML = `
            <div class="component-header">
                <h6><i class="fas fa-chart-line"></i> Chart Widget</h6>
                <button class="btn btn-sm btn-outline-danger component-remove">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="component-content">
                <label class="form-label">Chart Type</label>
                <select class="form-select">
                    <option value="line">Line Chart</option>
                    <option value="bar">Bar Chart</option>
                    <option value="pie">Pie Chart</option>
                    <option value="area">Area Chart</option>
                </select>
                <div class="chart-preview">
                    <canvas width="200" height="100"></canvas>
                </div>
            </div>
        `;
        return component;
    },

    // Utility Methods
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    hasFormChanged() {
        const currentData = this.getCurrentFormData();
        const savedData = localStorage.getItem('budget_elasticity_autosave');

        if (!savedData) return true;

        try {
            const parsed = JSON.parse(savedData);
            return JSON.stringify(currentData) !== JSON.stringify(parsed.data);
        } catch (e) {
            return true;
        }
    },

    getCurrentFormData() {
        const form = document.getElementById('budgetForm');
        if (!form) return {};

        const formData = new FormData(form);
        const data = {};

        for (let [key, value] of formData.entries()) {
            data[key] = value;
        }

        return data;
    },

    focusSearch() {
        const searchInput = document.querySelector('.search-input');
        if (searchInput) {
            searchInput.focus();
        }
    },

    createNewScenario() {
        const scenarioName = prompt('Enter scenario name:');
        if (scenarioName) {
            const scenario = {
                id: Date.now().toString(),
                name: scenarioName,
                data: this.getCurrentFormData(),
                created: new Date().toISOString()
            };

            this.state.scenarios.set(scenario.id, scenario);
            this.state.currentScenario = scenario.id;
            this.updateScenarioTabs();
            this.announceToScreenReader(`New scenario "${scenarioName}" created`);
        }
    },

    duplicateCurrentScenario() {
        if (!this.state.currentScenario) return;

        const current = this.state.scenarios.get(this.state.currentScenario);
        if (!current) return;

        const newName = prompt('Enter name for duplicated scenario:', `${current.name} (Copy)`);
        if (newName) {
            const duplicate = {
                id: Date.now().toString(),
                name: newName,
                data: { ...current.data },
                created: new Date().toISOString()
            };

            this.state.scenarios.set(duplicate.id, duplicate);
            this.state.currentScenario = duplicate.id;
            this.updateScenarioTabs();
            this.announceToScreenReader(`Scenario duplicated as "${newName}"`);
        }
    },

    saveCurrentScenario() {
        if (!this.state.currentScenario) {
            this.createNewScenario();
            return;
        }

        const scenario = this.state.scenarios.get(this.state.currentScenario);
        if (scenario) {
            scenario.data = this.getCurrentFormData();
            scenario.modified = new Date().toISOString();
            this.announceToScreenReader(`Scenario "${scenario.name}" saved`);
        }
    },

    updateScenarioTabs() {
        const tabsContainer = document.querySelector('.scenario-tabs');
        if (!tabsContainer) return;

        tabsContainer.innerHTML = '';

        this.state.scenarios.forEach((scenario, id) => {
            const tab = document.createElement('div');
            tab.className = `scenario-tab ${id === this.state.currentScenario ? 'active' : ''}`;
            tab.innerHTML = `
                <span>${scenario.name}</span>
                <button class="tab-close" data-scenario-id="${id}">
                    <i class="fas fa-times"></i>
                </button>
            `;

            tab.addEventListener('click', (e) => {
                if (!e.target.closest('.tab-close')) {
                    this.switchToScenario(id);
                }
            });

            tab.querySelector('.tab-close').addEventListener('click', (e) => {
                e.stopPropagation();
                this.removeScenario(id);
            });

            tabsContainer.appendChild(tab);
        });
    },

    switchToScenario(scenarioId) {
        this.state.currentScenario = scenarioId;
        const scenario = this.state.scenarios.get(scenarioId);
        if (scenario) {
            this.loadScenarioData(scenario.data);
            this.updateScenarioTabs();
            this.announceToScreenReader(`Switched to scenario "${scenario.name}"`);
        }
    },

    removeScenario(scenarioId) {
        const scenario = this.state.scenarios.get(scenarioId);
        if (!scenario) return;

        if (confirm(`Are you sure you want to delete scenario "${scenario.name}"?`)) {
            this.state.scenarios.delete(scenarioId);

            if (this.state.currentScenario === scenarioId) {
                const remaining = Array.from(this.state.scenarios.keys());
                this.state.currentScenario = remaining.length > 0 ? remaining[0] : null;
            }

            this.updateScenarioTabs();
            this.announceToScreenReader(`Scenario "${scenario.name}" deleted`);
        }
    },

    loadScenarioData(data) {
        const form = document.getElementById('budgetForm');
        if (!form || !data) return;

        Object.keys(data).forEach(key => {
            const input = form.querySelector(`[name="${key}"]`);
            if (input) {
                input.value = data[key];
                // Trigger change event to update any dependent UI
                input.dispatchEvent(new Event('change', { bubbles: true }));
            }
        });
    },

    manageTourFocus(e) {
        const tooltip = document.getElementById('tourTooltip');
        if (!tooltip) return;

        const focusableElements = tooltip.querySelectorAll(
            'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );

        const firstElement = focusableElements[0];
        const lastElement = focusableElements[focusableElements.length - 1];

        if (e.shiftKey) {
            if (document.activeElement === firstElement) {
                e.preventDefault();
                lastElement.focus();
            }
        } else {
            if (document.activeElement === lastElement) {
                e.preventDefault();
                firstElement.focus();
            }
        }
    },

    detectHighContrastMode() {
        if (window.matchMedia && window.matchMedia('(prefers-contrast: high)').matches) {
            document.body.classList.add('high-contrast');
            this.preferences.highContrast = true;
        }
    },

    printReport() {
        window.print();
    }
};

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (window.BudgetElasticity) {
        window.BudgetElasticity.cleanup();
    }
});

// Export for global access
window.BudgetElasticity = BudgetElasticity;
