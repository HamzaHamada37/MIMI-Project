/**
 * ML Marketing Simulator JavaScript
 * Handles API calls, UI interactions, and Chart.js visualizations
 */

class MLSimulator {
    constructor() {
        this.groupsData = null;
        this.adjustments = [];
        this.chart = null;
        this.baselineData = null;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.loadGroupsData();
        this.initChart();
    }
    
    setupEventListeners() {
        // Budget slider
        const slider = document.getElementById('budget-slider');
        const sliderValue = document.getElementById('slider-value');
        
        slider.addEventListener('input', (e) => {
            sliderValue.textContent = `${e.target.value}x`;
        });
        
        // Buttons
        document.getElementById('add-adjustment').addEventListener('click', () => {
            this.addAdjustment();
        });
        
        document.getElementById('simulate-btn').addEventListener('click', () => {
            this.runSimulation();
        });
        
        document.getElementById('reset-btn').addEventListener('click', () => {
            this.resetSimulation();
        });
        
        // Dependent dropdowns
        document.getElementById('city-select').addEventListener('change', () => {
            this.updateDependentDropdowns();
        });
        
        document.getElementById('agency-select').addEventListener('change', () => {
            this.updateDependentDropdowns();
        });
    }
    
    async loadGroupsData() {
        try {
            this.showLoading(true);
            
            const response = await fetch('/api/ml/groups');
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const data = await response.json();
            this.groupsData = data;
            this.baselineData = data;
            
            this.populateDropdowns();
            this.updateBaselineKPIs();
            this.updateChart(data.groups);
            
            this.hideError();
        } catch (error) {
            console.error('Error loading groups data:', error);
            this.showError(`Failed to load marketing groups: ${error.message}`);
        } finally {
            this.showLoading(false);
        }
    }
    
    populateDropdowns() {
        if (!this.groupsData) return;
        
        const { cities, agencies, sectors } = this.groupsData.summary;
        
        this.populateSelect('city-select', cities);
        this.populateSelect('agency-select', agencies);
        this.populateSelect('sector-select', sectors);
    }
    
    populateSelect(selectId, options) {
        const select = document.getElementById(selectId);
        const currentValue = select.value;
        
        // Clear existing options except the first one
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }
        
        // Add new options
        options.forEach(option => {
            const optionElement = document.createElement('option');
            optionElement.value = option;
            optionElement.textContent = option;
            select.appendChild(optionElement);
        });
        
        // Restore selection if still valid
        if (options.includes(currentValue)) {
            select.value = currentValue;
        }
    }
    
    updateDependentDropdowns() {
        if (!this.groupsData) return;
        
        const city = document.getElementById('city-select').value;
        const agency = document.getElementById('agency-select').value;
        
        // Filter groups based on current selections
        let filteredGroups = this.groupsData.groups;
        
        if (city) {
            filteredGroups = filteredGroups.filter(g => g.city === city);
        }
        
        if (agency) {
            filteredGroups = filteredGroups.filter(g => g.agency === agency);
        }
        
        // Update available options
        const availableAgencies = [...new Set(filteredGroups.map(g => g.agency))].sort();
        const availableSectors = [...new Set(filteredGroups.map(g => g.sector))].sort();
        
        if (city && !agency) {
            this.populateSelect('agency-select', availableAgencies);
        }
        
        this.populateSelect('sector-select', availableSectors);
    }
    
    addAdjustment() {
        const city = document.getElementById('city-select').value;
        const agency = document.getElementById('agency-select').value;
        const sector = document.getElementById('sector-select').value;
        const multiplier = parseFloat(document.getElementById('budget-slider').value);
        
        if (!city || !agency || !sector) {
            this.showError('Please select city, agency, and sector before adding adjustment.');
            return;
        }
        
        // Check if adjustment already exists
        const existingIndex = this.adjustments.findIndex(adj => 
            adj.city === city && adj.agency === agency && adj.sector === sector
        );
        
        const adjustment = {
            city,
            agency,
            sector,
            budget_multiplier: multiplier
        };
        
        if (existingIndex >= 0) {
            // Update existing adjustment
            this.adjustments[existingIndex] = adjustment;
        } else {
            // Add new adjustment
            this.adjustments.push(adjustment);
        }
        
        this.updateAdjustmentsList();
        this.clearSelections();
        this.hideError();
    }
    
    removeAdjustment(index) {
        this.adjustments.splice(index, 1);
        this.updateAdjustmentsList();
    }
    
    updateAdjustmentsList() {
        const container = document.getElementById('adjustments-list');
        
        if (this.adjustments.length === 0) {
            container.innerHTML = '';
            return;
        }
        
        const html = `
            <h4><i class="fas fa-list"></i> Budget Adjustments (${this.adjustments.length})</h4>
            <div class="adjustments-grid">
                ${this.adjustments.map((adj, index) => `
                    <div class="adjustment-item">
                        <div class="adjustment-info">
                            <strong>${adj.city} - ${adj.agency} - ${adj.sector}</strong>
                            <span class="multiplier">${adj.budget_multiplier}x budget</span>
                        </div>
                        <button class="btn-remove" onclick="mlSimulator.removeAdjustment(${index})">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                `).join('')}
            </div>
        `;
        
        container.innerHTML = html;
    }
    
    clearSelections() {
        document.getElementById('city-select').value = '';
        document.getElementById('agency-select').value = '';
        document.getElementById('sector-select').value = '';
        document.getElementById('budget-slider').value = '1.0';
        document.getElementById('slider-value').textContent = '1.0x';
        
        // Reset dropdowns
        this.populateDropdowns();
    }
    
    async runSimulation() {
        if (this.adjustments.length === 0) {
            this.showError('Please add at least one budget adjustment before running simulation.');
            return;
        }
        
        try {
            this.showLoading(true);
            
            const margin = parseFloat(document.getElementById('margin-input').value) / 100;
            
            const payload = {
                adjustments: this.adjustments,
                margin: margin
            };
            
            const response = await fetch('/api/ml/simulate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload)
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const data = await response.json();
            
            this.updateSimulationResults(data);
            this.updateChart(data.groups);
            this.hideError();
            
        } catch (error) {
            console.error('Error running simulation:', error);
            this.showError(`Simulation failed: ${error.message}`);
        } finally {
            this.showLoading(false);
        }
    }
    
    updateSimulationResults(data) {
        const { summary } = data;
        
        // Update KPI cards
        document.getElementById('total-budget').textContent = 
            this.formatCurrency(summary.total_new_budget);
        document.getElementById('predicted-revenue').textContent = 
            this.formatCurrency(summary.total_pred_revenue);
        document.getElementById('predicted-profit').textContent = 
            this.formatCurrency(summary.total_pred_profit);
        document.getElementById('total-groups').textContent = 
            data.groups.length.toLocaleString();
        
        // Update change indicators
        if (this.baselineData) {
            const baselineBudget = this.baselineData.summary.total_baseline_budget;
            const baselineRevenue = this.baselineData.summary.total_revenue;
            const baselineProfit = baselineRevenue * 0.2 - baselineBudget; // Assuming 20% margin
            
            this.updateChangeIndicator('budget-change', summary.total_new_budget, baselineBudget);
            this.updateChangeIndicator('revenue-change', summary.total_pred_revenue, baselineRevenue);
            this.updateChangeIndicator('profit-change', summary.total_pred_profit, baselineProfit);
            
            document.getElementById('groups-affected').textContent = 
                `${summary.adjustments_applied} adjustments`;
        }
    }
    
    updateChangeIndicator(elementId, newValue, baselineValue) {
        const element = document.getElementById(elementId);
        const change = newValue - baselineValue;
        const percentChange = (change / baselineValue) * 100;
        
        element.textContent = `${change >= 0 ? '+' : ''}${this.formatCurrency(change)} (${percentChange.toFixed(1)}%)`;
        element.className = `kpi-change ${change >= 0 ? 'positive' : 'negative'}`;
    }
    
    updateBaselineKPIs() {
        if (!this.baselineData) return;
        
        const { summary } = this.baselineData;
        
        document.getElementById('total-budget').textContent = 
            this.formatCurrency(summary.total_baseline_budget);
        document.getElementById('predicted-revenue').textContent = 
            this.formatCurrency(summary.total_revenue);
        
        const baselineProfit = summary.total_revenue * 0.2 - summary.total_baseline_budget;
        document.getElementById('predicted-profit').textContent = 
            this.formatCurrency(baselineProfit);
        document.getElementById('total-groups').textContent = 
            summary.total_groups.toLocaleString();
    }
    
    initChart() {
        const ctx = document.getElementById('revenue-chart').getContext('2d');
        
        this.chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'Baseline Revenue',
                    data: [],
                    backgroundColor: 'rgba(212, 175, 55, 0.7)',
                    borderColor: 'rgba(212, 175, 55, 1)',
                    borderWidth: 2
                }, {
                    label: 'Predicted Revenue',
                    data: [],
                    backgroundColor: 'rgba(184, 148, 31, 0.7)',
                    borderColor: 'rgba(184, 148, 31, 1)',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `${context.dataset.label}: ${mlSimulator.formatCurrency(context.parsed.y)}`;
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return mlSimulator.formatCurrency(value);
                            }
                        }
                    }
                }
            }
        });
    }
    
    updateChart(groups) {
        if (!this.chart || !groups) return;
        
        // Get top 10 groups by revenue for better visualization
        const sortedGroups = groups
            .sort((a, b) => b.total_revenue - a.total_revenue)
            .slice(0, 10);
        
        const labels = sortedGroups.map(g => `${g.city}-${g.sector}`);
        const baselineData = sortedGroups.map(g => g.total_revenue);
        const predictedData = sortedGroups.map(g => g.pred_revenue || g.total_revenue);
        
        this.chart.data.labels = labels;
        this.chart.data.datasets[0].data = baselineData;
        this.chart.data.datasets[1].data = predictedData;
        
        this.chart.update();
    }
    
    resetSimulation() {
        this.adjustments = [];
        this.updateAdjustmentsList();
        this.clearSelections();
        this.updateBaselineKPIs();
        
        if (this.baselineData) {
            this.updateChart(this.baselineData.groups);
        }
        
        // Reset change indicators
        document.getElementById('budget-change').textContent = '-';
        document.getElementById('revenue-change').textContent = '-';
        document.getElementById('profit-change').textContent = '-';
        document.getElementById('groups-affected').textContent = '-';
        
        this.hideError();
    }
    
    formatCurrency(value) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(value);
    }
    
    showLoading(show) {
        const loading = document.getElementById('loading');
        if (show) {
            loading.classList.add('show');
        } else {
            loading.classList.remove('show');
        }
    }
    
    showError(message) {
        const errorElement = document.getElementById('error-message');
        errorElement.textContent = message;
        errorElement.classList.add('show');
    }
    
    hideError() {
        const errorElement = document.getElementById('error-message');
        errorElement.classList.remove('show');
    }
}

// Initialize the ML Simulator when the page loads
let mlSimulator;
document.addEventListener('DOMContentLoaded', () => {
    mlSimulator = new MLSimulator();
});

// Add CSS for adjustment items
const style = document.createElement('style');
style.textContent = `
    .adjustments-grid {
        display: flex;
        flex-direction: column;
        gap: 10px;
        margin-top: 15px;
    }
    
    .adjustment-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 15px;
        background: #F8F9FA;
        border-radius: 8px;
        border-left: 4px solid #D4AF37;
    }
    
    .adjustment-info {
        display: flex;
        flex-direction: column;
        gap: 4px;
    }
    
    .adjustment-info strong {
        color: #2C2C2C;
        font-size: 14px;
    }
    
    .multiplier {
        color: #D4AF37;
        font-weight: 600;
        font-size: 12px;
    }
    
    .btn-remove {
        background: #DC3545;
        color: white;
        border: none;
        border-radius: 50%;
        width: 30px;
        height: 30px;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: background-color 0.3s ease;
    }
    
    .btn-remove:hover {
        background: #C82333;
    }
`;
document.head.appendChild(style);
