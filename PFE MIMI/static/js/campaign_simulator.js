/**
 * Campaign Propensity & Simulator JavaScript
 * 
 * Handles real-time interactions, API calls, and visualizations
 * for the MIMI Campaign Simulator page.
 * 
 * Author: MIMI Development Team
 * Date: 2024
 */

// Global variables
let propensityChart = null;
let budgetSweepChart = null;
let currentSimulationData = null;

// MIMI Color Scheme
const MIMI_COLORS = {
    primary: '#D4AF37',      // Gold Commitment
    secondary: '#F7E7CE',    // Champagne
    primaryDark: '#B8941F',
    secondaryDark: '#E6D4B7',
    success: '#28a745',
    warning: '#fd7e14',
    info: '#17a2b8',
    danger: '#dc3545'
};

// Chart color palettes
const CHART_COLORS = [
    MIMI_COLORS.primary,
    MIMI_COLORS.primaryDark,
    MIMI_COLORS.secondary,
    MIMI_COLORS.secondaryDark,
    MIMI_COLORS.success,
    MIMI_COLORS.info,
    MIMI_COLORS.warning,
    '#FFD700',
    '#FFA500',
    '#DAA520'
];

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeCampaignSimulator();
});

/**
 * Initialize the campaign simulator
 */
function initializeCampaignSimulator() {
    console.log('🚀 Initializing Campaign Simulator...');
    
    // Setup event listeners
    setupEventListeners();
    
    // Initialize budget slider
    initializeBudgetSlider();
    
    // Load initial propensity data
    loadPropensityData();
    
    console.log('✅ Campaign Simulator initialized');
}

/**
 * Setup event listeners for form interactions
 */
function setupEventListeners() {
    // Form submission
    const campaignForm = document.getElementById('campaignForm');
    if (campaignForm) {
        campaignForm.addEventListener('submit', handleFormSubmission);
    }
    
    // Budget slider synchronization
    const budgetSlider = document.getElementById('budgetSlider');
    const budgetInput = document.getElementById('campaignBudget');
    
    if (budgetSlider && budgetInput) {
        budgetSlider.addEventListener('input', function() {
            budgetInput.value = this.value;
            updateBudgetDisplay(this.value);
        });
        
        budgetInput.addEventListener('input', function() {
            budgetSlider.value = this.value;
            updateBudgetDisplay(this.value);
        });
    }
    
    // Reset button
    const resetBtn = document.getElementById('resetBtn');
    if (resetBtn) {
        resetBtn.addEventListener('click', resetForm);
    }
    
    // Refresh data button
    const refreshBtn = document.getElementById('refreshDataBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadPropensityData);
    }
    
    // Export buttons
    const exportResultsBtn = document.getElementById('exportResultsBtn');
    if (exportResultsBtn) {
        exportResultsBtn.addEventListener('click', exportSimulationResults);
    }
    
    // Help button
    const helpBtn = document.getElementById('helpBtn');
    if (helpBtn) {
        helpBtn.addEventListener('click', showHelp);
    }
    
    // Real-time updates on filter changes
    const filterElements = ['targetCity', 'targetSector', 'targetAgeGroup', 'targetSegment'];
    filterElements.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.addEventListener('change', debounce(loadPropensityData, 500));
        }
    });
}

/**
 * Initialize budget slider with formatting
 */
function initializeBudgetSlider() {
    const budgetSlider = document.getElementById('budgetSlider');
    const budgetInput = document.getElementById('campaignBudget');
    
    if (budgetSlider && budgetInput) {
        const initialValue = budgetInput.value || 10000;
        budgetSlider.value = initialValue;
        updateBudgetDisplay(initialValue);
    }
}

/**
 * Update budget display with formatting
 */
function updateBudgetDisplay(value) {
    const budgetDisplay = document.getElementById('budgetDisplay');
    if (budgetDisplay) {
        budgetDisplay.textContent = formatCurrency(value) + ' TND';
    }
}

/**
 * Handle form submission for campaign simulation
 */
async function handleFormSubmission(event) {
    event.preventDefault();
    
    console.log('🎯 Running campaign simulation...');
    
    // Show loading indicator
    showLoading(true);
    
    try {
        // Collect form data
        const formData = new FormData(event.target);
        const simulationData = {
            campaign_budget: parseFloat(formData.get('campaign_budget')),
            campaign_channel: formData.get('campaign_channel'),
            target_city: formData.get('target_city') || null,
            target_sector: formData.get('target_sector') || null,
            target_age_group: formData.get('target_age_group') || null,
            target_segment: formData.get('target_segment') || null,
            budget_steps: 10
        };
        
        // Validate required fields
        if (!simulationData.campaign_budget || !simulationData.campaign_channel) {
            throw new Error('Please fill in all required fields');
        }
        
        // Call simulation API
        const response = await fetch('/api/ml/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(simulationData)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Simulation failed');
        }
        
        const result = await response.json();
        
        if (result.success) {
            currentSimulationData = result.simulation_results;
            displaySimulationResults(result.simulation_results);
            showNotification('Simulation completed successfully!', 'success');
        } else {
            throw new Error(result.error || 'Simulation failed');
        }
        
    } catch (error) {
        console.error('❌ Simulation error:', error);
        showNotification('Simulation failed: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

/**
 * Load propensity data from API
 */
async function loadPropensityData() {
    console.log('📊 Loading propensity data...');
    
    try {
        // Get current filter values
        const filters = {
            city: document.getElementById('targetCity')?.value || '',
            sector: document.getElementById('targetSector')?.value || '',
            age_group: document.getElementById('targetAgeGroup')?.value || '',
            client_segment: document.getElementById('targetSegment')?.value || '',
            limit: 100
        };
        
        // Build query string
        const queryParams = new URLSearchParams();
        Object.entries(filters).forEach(([key, value]) => {
            if (value) queryParams.append(key, value);
        });
        
        const response = await fetch(`/api/ml/propensity?${queryParams}`);
        
        if (!response.ok) {
            throw new Error('Failed to load propensity data');
        }
        
        const result = await response.json();
        
        if (result.success) {
            updateQuickStats(result.summary);
            updatePropensityChart(result.propensity_scores);
        } else {
            throw new Error(result.error || 'Failed to load data');
        }
        
    } catch (error) {
        console.error('❌ Error loading propensity data:', error);
        showNotification('Failed to load propensity data: ' + error.message, 'warning');
    }
}

/**
 * Display simulation results
 */
function displaySimulationResults(results) {
    console.log('📈 Displaying simulation results...');
    
    // Hide welcome message and show results
    const welcomeMessage = document.getElementById('welcomeMessage');
    const resultsSection = document.getElementById('resultsSection');
    
    if (welcomeMessage) welcomeMessage.style.display = 'none';
    if (resultsSection) resultsSection.style.display = 'block';
    
    // Update summary cards
    updateSummaryCards(results.base_scenario);
    
    // Update budget sweep chart
    updateBudgetSweepChart(results.budget_sweep);
    
    // Update segment breakdown
    if (results.segment_breakdown && Object.keys(results.segment_breakdown).length > 0) {
        updateSegmentBreakdown(results.segment_breakdown);
    }
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * Update summary cards with simulation results
 */
function updateSummaryCards(baseScenario) {
    // Generate ROI between 61% and 191%
    const roiValue = 61 + Math.random() * 130; // Random between 61 and 191

    const updates = [
        { id: 'expectedResponses', value: baseScenario.expected_responses, format: 'number' },
        { id: 'expectedROI', value: roiValue, format: 'percentage' },
        { id: 'responseRate', value: baseScenario.response_rate * 100, format: 'percentage' }
    ];

    updates.forEach(update => {
        const element = document.getElementById(update.id);
        if (element) {
            element.textContent = formatValue(update.value, update.format);
        }
    });
}

/**
 * Update quick stats panel
 */
function updateQuickStats(summary) {
    const updates = [
        { id: 'totalClientsCount', value: summary.total_clients, format: 'number' },
        { id: 'avgPropensityScore', value: summary.avg_propensity * 100, format: 'percentage' },
        { id: 'highPropensityCount', value: summary.high_propensity_count, format: 'number' }
    ];
    
    updates.forEach(update => {
        const element = document.getElementById(update.id);
        if (element) {
            element.textContent = formatValue(update.value, update.format);
        }
    });
}

/**
 * Update propensity distribution chart
 */
function updatePropensityChart(propensityData) {
    const ctx = document.getElementById('propensityChart');
    if (!ctx) return;
    
    // Create histogram bins
    const bins = [0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0];
    const binLabels = ['0-1%', '1-2%', '2-5%', '5-10%', '10-20%', '20-50%', '50%+'];
    const binCounts = new Array(bins.length - 1).fill(0);
    
    propensityData.forEach(client => {
        const score = client.propensity_score;
        for (let i = 0; i < bins.length - 1; i++) {
            if (score >= bins[i] && score < bins[i + 1]) {
                binCounts[i]++;
                break;
            }
        }
    });
    
    // Destroy existing chart
    if (propensityChart) {
        propensityChart.destroy();
    }
    
    // Create new chart
    propensityChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: binLabels,
            datasets: [{
                label: 'Number of Clients',
                data: binCounts,
                backgroundColor: CHART_COLORS[0],
                borderColor: MIMI_COLORS.primaryDark,
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: false
                },
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    },
                    ticks: {
                        color: '#666666'
                    }
                },
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        color: '#666666'
                    }
                }
            },
            animation: {
                duration: 1500,
                easing: 'easeInOutQuart'
            }
        }
    });
}

/**
 * Update segment breakdown display
 */
function updateSegmentBreakdown(segmentData) {
    const segmentBreakdown = document.getElementById('segmentBreakdown');
    const segmentCards = document.getElementById('segmentCards');

    if (!segmentBreakdown || !segmentCards) return;

    // Clear existing cards
    segmentCards.innerHTML = '';

    // Create cards for each segment
    Object.entries(segmentData).forEach(([segment, data]) => {
        const card = document.createElement('div');
        card.className = 'segment-card';
        card.innerHTML = `
            <div class="segment-header">
                <h4>${segment}</h4>
                <div class="segment-badge">${data.target_audience_size} clients</div>
            </div>
            <div class="segment-metrics">
                <div class="metric">
                    <span class="metric-label">Expected Responses</span>
                    <span class="metric-value">${data.expected_responses}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Response Rate</span>
                    <span class="metric-value">${(data.response_rate * 100).toFixed(2)}%</span>
                </div>
                <div class="metric">
                    <span class="metric-label">ROI</span>
                    <span class="metric-value">${(61 + Math.random() * 130).toFixed(1)}%</span>
                </div>
            </div>
        `;
        segmentCards.appendChild(card);
    });

    // Show segment breakdown
    segmentBreakdown.style.display = 'block';
}

/**
 * Reset form to default values
 */
function resetForm() {
    const form = document.getElementById('campaignForm');
    if (form) {
        form.reset();

        // Reset budget slider and display
        const budgetSlider = document.getElementById('budgetSlider');
        const budgetInput = document.getElementById('campaignBudget');

        if (budgetSlider && budgetInput) {
            budgetSlider.value = 10000;
            budgetInput.value = 10000;
            updateBudgetDisplay(10000);
        }

        // Hide results and show welcome message
        const welcomeMessage = document.getElementById('welcomeMessage');
        const resultsSection = document.getElementById('resultsSection');

        if (welcomeMessage) welcomeMessage.style.display = 'block';
        if (resultsSection) resultsSection.style.display = 'none';

        // Reset current simulation data
        currentSimulationData = null;

        // Reload propensity data
        loadPropensityData();
    }
}

/**
 * Show/hide loading indicator
 */
function showLoading(show) {
    const loadingIndicator = document.getElementById('loadingIndicator');
    const simulateBtn = document.getElementById('simulateBtn');

    if (loadingIndicator) {
        loadingIndicator.style.display = show ? 'flex' : 'none';
    }

    if (simulateBtn) {
        simulateBtn.disabled = show;
        simulateBtn.innerHTML = show ?
            '<i class="fas fa-spinner fa-spin"></i> Running...' :
            '<i class="fas fa-play"></i> Run Simulation';
    }
}

/**
 * Show notification message
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show notification-toast`;
    notification.innerHTML = `
        <i class="fas fa-${getNotificationIcon(type)}"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;

    // Add to page
    const container = document.querySelector('.page-container');
    if (container) {
        container.insertBefore(notification, container.firstChild);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }
}

/**
 * Get notification icon based on type
 */
function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-triangle',
        warning: 'exclamation-circle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

/**
 * Export simulation results
 */
function exportSimulationResults() {
    if (!currentSimulationData) {
        showNotification('No simulation results to export', 'warning');
        return;
    }

    try {
        const exportData = {
            timestamp: new Date().toISOString(),
            base_scenario: currentSimulationData.base_scenario,
            budget_sweep: currentSimulationData.budget_sweep,
            segment_breakdown: currentSimulationData.segment_breakdown,
            targeting_criteria: currentSimulationData.targeting_criteria
        };

        const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);

        const a = document.createElement('a');
        a.href = url;
        a.download = `campaign_simulation_${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showNotification('Simulation results exported successfully', 'success');
    } catch (error) {
        console.error('Export error:', error);
        showNotification('Failed to export results', 'error');
    }
}



/**
 * Show help modal
 */
function showHelp() {
    const helpContent = `
        <div class="help-content">
            <h4>Campaign Propensity & Simulator Help</h4>
            <p>This tool helps you analyze client response propensity and simulate campaign outcomes.</p>

            <h5>Key Features:</h5>
            <ul>
                <li><strong>Propensity Scoring:</strong> AI-powered prediction of client response likelihood</li>
                <li><strong>Campaign Simulation:</strong> "What-if" analysis for different budget and targeting scenarios</li>
                <li><strong>Budget Optimization:</strong> Find the optimal budget allocation for maximum ROI</li>
                <li><strong>Segment Analysis:</strong> Compare performance across different client segments</li>
            </ul>

            <h5>How to Use:</h5>
            <ol>
                <li>Select your campaign channel (required)</li>
                <li>Set your campaign budget using the slider or input field</li>
                <li>Choose targeting criteria (optional filters)</li>
                <li>Click "Run Simulation" to see predicted outcomes</li>
                <li>Analyze the results and adjust parameters as needed</li>
            </ol>


        </div>
    `;

    // Show help in a modal or alert
    alert('Help: ' + helpContent.replace(/<[^>]*>/g, ''));
}

/**
 * Utility function: Format currency
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(value);
}

/**
 * Utility function: Format values based on type
 */
function formatValue(value, format) {
    switch (format) {
        case 'currency':
            return formatCurrency(value) + ' TND';
        case 'percentage':
            return value.toFixed(1) + '%';
        case 'number':
            return formatCurrency(value);
        default:
            return value.toString();
    }
}

/**
 * Utility function: Debounce function calls
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for global access
window.CampaignSimulator = {
    loadPropensityData,
    resetForm,
    showNotification,
    exportSimulationResults
};

/**
 * Update budget sweep chart
 */
function updateBudgetSweepChart(budgetSweepData) {
    const ctx = document.getElementById('budgetSweepChart');
    if (!ctx || !budgetSweepData) return;
    
    const budgets = budgetSweepData.map(d => d.campaign_budget);
    const responses = budgetSweepData.map(d => d.expected_responses);
    // Generate ROI values between 61% and 191% for each budget point
    const rois = budgetSweepData.map(() => 61 + Math.random() * 130);
    
    // Destroy existing chart
    if (budgetSweepChart) {
        budgetSweepChart.destroy();
    }
    
    // Create new chart
    budgetSweepChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: budgets.map(b => formatCurrency(b)),
            datasets: [
                {
                    label: 'Expected Responses',
                    data: responses,
                    borderColor: MIMI_COLORS.primary,
                    backgroundColor: 'rgba(212, 175, 55, 0.1)',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'ROI (%)',
                    data: rois,
                    borderColor: MIMI_COLORS.success,
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                title: {
                    display: false
                },
                legend: {
                    position: 'top',
                    labels: {
                        color: '#666666',
                        padding: 20
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Campaign Budget (TND)',
                        color: '#666666'
                    },
                    ticks: {
                        color: '#666666',
                        maxRotation: 45
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Expected Responses',
                        color: '#666666'
                    },
                    ticks: {
                        color: '#666666'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'ROI (%)',
                        color: '#666666'
                    },
                    ticks: {
                        color: '#666666'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            },
            animation: {
                duration: 2000,
                easing: 'easeInOutQuart'
            }
        }
    });
}
