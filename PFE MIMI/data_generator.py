#!/usr/bin/env python3
"""
Comprehensive Synthetic Marketing Budget Dataset Generator for MIMI
Based on CLIENT.xlsx structure analysis

Generates:
1. Historical marketing budget allocations (12 months)
2. Campaign response rates correlated with client characteristics
3. Budget-to-revenue conversion rates with realistic elasticity curves
4. Seasonal variations and market segment behaviors
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import os

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

class MarketingDataGenerator:
    """Generate synthetic marketing budget and campaign data"""
    
    def __init__(self):
        """Initialize generator with realistic business parameters"""
        
        # Load existing client data for reference
        self.client_df = self._load_client_data()
        
        # Business parameters based on CLIENT.xlsx analysis
        self.cities = ['TUNIS', 'SFAX', 'SOUSSE', 'BEN AROUS', 'ARIANA', 'BIZERTE', 'KAIROUAN', 
                      'MONASTIR', 'NABEUL', 'KASSERINE', 'GRAND TUNIS', 'CITE MAHRAJENE']
        
        self.banks = ['BIAT', 'STB', 'ATB', 'ATTIJARI BANK', 'UIB', 'BNA', 'AMEN BANK']
        
        self.sectors = ['TRANSPORT', 'INDUSTRIE', 'MEDICAL', 'CONTENTIEUX', 'RECOUVREMENT',
                       'ADMINISTRATION PUBLIQUE', 'COMMERCE', 'SERVICES', 'AGRICULTURE']
        
        self.campaign_types = ['EMAIL', 'SMS', 'DIGITAL_ADS', 'DIRECT_MAIL', 'TELEMARKETING', 
                              'SOCIAL_MEDIA', 'EVENTS', 'PARTNERSHIPS']
        
        # Seasonal factors (monthly multipliers)
        self.seasonal_factors = {
            1: 0.85,   # January - post-holiday low
            2: 0.90,   # February
            3: 1.05,   # March - spring uptick
            4: 1.10,   # April
            5: 1.15,   # May - peak season
            6: 1.20,   # June - peak season
            7: 0.95,   # July - summer slowdown
            8: 0.80,   # August - vacation period
            9: 1.10,   # September - back to business
            10: 1.15,  # October - strong quarter
            11: 1.25,  # November - pre-holiday push
            12: 1.05   # December - holiday season
        }
        
        # Age group response rates
        self.age_response_rates = {
            '18-25': 0.12,
            '26-35': 0.18,
            '36-45': 0.22,
            '46-55': 0.19,
            '56-65': 0.15,
            '65+': 0.08
        }
        
        # Income level multipliers
        self.income_multipliers = {
            'LOW': 0.7,
            'MEDIUM': 1.0,
            'HIGH': 1.4,
            'PREMIUM': 2.1
        }
    
    def _load_client_data(self) -> pd.DataFrame:
        """Load and clean CLIENT.xlsx data"""
        try:
            df = pd.read_excel('CLIENT.xlsx')
            print(f"Loaded {len(df)} client records from CLIENT.xlsx")
            return df
        except Exception as e:
            print(f"Warning: Could not load CLIENT.xlsx: {e}")
            return pd.DataFrame()
    
    def generate_client_demographics(self, n_clients: int = 5000) -> pd.DataFrame:
        """Generate synthetic client demographics based on real data patterns"""
        
        clients = []
        
        for i in range(n_clients):
            # Generate age with realistic distribution
            age = np.random.choice([
                np.random.randint(18, 26),  # 18-25
                np.random.randint(26, 36),  # 26-35
                np.random.randint(36, 46),  # 36-45
                np.random.randint(46, 56),  # 46-55
                np.random.randint(56, 66),  # 56-65
                np.random.randint(66, 81)   # 65+
            ], p=[0.15, 0.25, 0.25, 0.20, 0.10, 0.05])
            
            age_group = self._get_age_group(age)
            
            # Generate income based on age and sector
            sector = np.random.choice(self.sectors)
            income_level = self._generate_income_level(age, sector)
            
            # Generate location with realistic distribution
            city = np.random.choice(self.cities, p=self._get_city_probabilities())
            
            # Generate bank preference
            bank = np.random.choice(self.banks)
            
            client = {
                'client_id': f'CLIENT_{i+1:05d}',
                'age': age,
                'age_group': age_group,
                'city': city,
                'bank': bank,
                'sector': sector,
                'income_level': income_level,
                'registration_date': self._generate_registration_date()
            }
            
            clients.append(client)
        
        return pd.DataFrame(clients)
    
    def _get_age_group(self, age: int) -> str:
        """Convert age to age group"""
        if age < 26: return '18-25'
        elif age < 36: return '26-35'
        elif age < 46: return '36-45'
        elif age < 56: return '46-55'
        elif age < 66: return '56-65'
        else: return '65+'
    
    def _generate_income_level(self, age: int, sector: str) -> str:
        """Generate income level based on age and sector"""
        # Base probabilities
        if sector in ['MEDICAL', 'ADMINISTRATION PUBLIQUE']:
            probs = [0.1, 0.3, 0.4, 0.2]  # Higher income sectors
        elif sector in ['TRANSPORT', 'AGRICULTURE']:
            probs = [0.4, 0.4, 0.15, 0.05]  # Lower income sectors
        else:
            probs = [0.25, 0.35, 0.25, 0.15]  # Mixed sectors
        
        # Age adjustment
        if age > 45:
            probs = [p * 0.8 if i < 2 else p * 1.2 for i, p in enumerate(probs)]
        
        # Normalize probabilities
        probs = np.array(probs) / sum(probs)
        
        return np.random.choice(['LOW', 'MEDIUM', 'HIGH', 'PREMIUM'], p=probs)
    
    def _get_city_probabilities(self) -> List[float]:
        """Get realistic city distribution probabilities"""
        # Based on Tunisia population distribution
        base_probs = [0.25, 0.15, 0.12, 0.10, 0.08, 0.06, 0.05, 0.04, 0.04, 0.03, 0.04, 0.04]
        return base_probs
    
    def _generate_registration_date(self) -> datetime:
        """Generate realistic client registration date"""
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2024, 1, 1)
        time_between = end_date - start_date
        days_between = time_between.days
        random_days = random.randrange(days_between)
        return start_date + timedelta(days=random_days)

    def generate_marketing_campaigns(self, clients_df: pd.DataFrame, n_months: int = 12) -> pd.DataFrame:
        """Generate historical marketing budget allocations and campaign data"""

        campaigns = []
        start_date = datetime(2023, 1, 1)

        for month in range(n_months):
            current_date = start_date + timedelta(days=30 * month)
            month_num = current_date.month
            seasonal_factor = self.seasonal_factors[month_num]

            # Generate campaigns for each city-sector-bank combination
            for city in self.cities:
                for sector in self.sectors:
                    for bank in self.banks:
                        # Filter clients for this segment
                        segment_clients = clients_df[
                            (clients_df['city'] == city) &
                            (clients_df['sector'] == sector) &
                            (clients_df['bank'] == bank)
                        ]

                        if len(segment_clients) == 0:
                            continue

                        # Generate multiple campaign types for this segment
                        for campaign_type in np.random.choice(self.campaign_types,
                                                            size=np.random.randint(1, 4),
                                                            replace=False):

                            # Calculate base budget based on segment size and characteristics
                            base_budget = self._calculate_base_budget(
                                len(segment_clients), sector, city, campaign_type
                            )

                            # Apply seasonal adjustment
                            budget_allocated = base_budget * seasonal_factor

                            # Add some randomness
                            budget_allocated *= np.random.uniform(0.8, 1.2)

                            # Calculate response rate based on segment characteristics
                            response_rate = self._calculate_response_rate(
                                segment_clients, campaign_type, month_num
                            )

                            # Calculate revenue generated with elasticity
                            revenue_generated = self._calculate_revenue_with_elasticity(
                                budget_allocated, response_rate, segment_clients
                            )

                            # Calculate cost per acquisition
                            responding_clients = len(segment_clients) * response_rate
                            cost_per_acquisition = budget_allocated / max(responding_clients, 1)

                            campaign = {
                                'campaign_id': f'CAMP_{len(campaigns)+1:06d}',
                                'month': current_date.strftime('%Y-%m'),
                                'city': city,
                                'sector': sector,
                                'bank': bank,
                                'campaign_type': campaign_type,
                                'client_count': len(segment_clients),
                                'budget_allocated': round(budget_allocated, 2),
                                'response_rate': round(response_rate, 4),
                                'revenue_generated': round(revenue_generated, 2),
                                'cost_per_acquisition': round(cost_per_acquisition, 2),
                                'seasonal_factor': seasonal_factor,
                                'roi': round((revenue_generated - budget_allocated) / budget_allocated, 4) if budget_allocated > 0 else 0
                            }

                            campaigns.append(campaign)

        return pd.DataFrame(campaigns)

    def _calculate_base_budget(self, client_count: int, sector: str, city: str, campaign_type: str) -> float:
        """Calculate base budget allocation based on segment characteristics"""

        # Base budget per client by sector
        sector_budgets = {
            'MEDICAL': 150,
            'ADMINISTRATION PUBLIQUE': 120,
            'INDUSTRIE': 100,
            'COMMERCE': 80,
            'SERVICES': 90,
            'TRANSPORT': 70,
            'AGRICULTURE': 60,
            'CONTENTIEUX': 110,
            'RECOUVREMENT': 95
        }

        # City multipliers (based on market size)
        city_multipliers = {
            'TUNIS': 1.3,
            'SFAX': 1.1,
            'SOUSSE': 1.0,
            'BEN AROUS': 1.2,
            'ARIANA': 1.1,
            'BIZERTE': 0.9,
            'KAIROUAN': 0.8,
            'MONASTIR': 0.9,
            'NABEUL': 0.85,
            'KASSERINE': 0.7,
            'GRAND TUNIS': 1.25,
            'CITE MAHRAJENE': 1.15
        }

        # Campaign type cost multipliers
        campaign_multipliers = {
            'EMAIL': 0.3,
            'SMS': 0.4,
            'DIGITAL_ADS': 1.2,
            'DIRECT_MAIL': 1.5,
            'TELEMARKETING': 2.0,
            'SOCIAL_MEDIA': 0.8,
            'EVENTS': 3.0,
            'PARTNERSHIPS': 1.8
        }

        base_per_client = sector_budgets.get(sector, 85)
        city_mult = city_multipliers.get(city, 1.0)
        campaign_mult = campaign_multipliers.get(campaign_type, 1.0)

        return client_count * base_per_client * city_mult * campaign_mult

    def _calculate_response_rate(self, segment_clients: pd.DataFrame, campaign_type: str, month: int) -> float:
        """Calculate response rate based on client characteristics and campaign type"""

        if len(segment_clients) == 0:
            return 0.0

        # Base response rates by campaign type
        base_rates = {
            'EMAIL': 0.08,
            'SMS': 0.12,
            'DIGITAL_ADS': 0.06,
            'DIRECT_MAIL': 0.04,
            'TELEMARKETING': 0.15,
            'SOCIAL_MEDIA': 0.10,
            'EVENTS': 0.25,
            'PARTNERSHIPS': 0.18
        }

        base_rate = base_rates.get(campaign_type, 0.08)

        # Adjust for age group distribution
        age_adjustment = 0
        for age_group in segment_clients['age_group'].value_counts().index:
            proportion = segment_clients['age_group'].value_counts()[age_group] / len(segment_clients)
            age_adjustment += proportion * self.age_response_rates.get(age_group, 0.1)

        # Adjust for income level
        income_adjustment = 0
        for income_level in segment_clients['income_level'].value_counts().index:
            proportion = segment_clients['income_level'].value_counts()[income_level] / len(segment_clients)
            income_adjustment += proportion * self.income_multipliers.get(income_level, 1.0)

        # Seasonal adjustment
        seasonal_adjustment = self.seasonal_factors[month]

        # Calculate final response rate
        final_rate = base_rate * age_adjustment * income_adjustment * seasonal_adjustment

        # Add some randomness and cap at reasonable limits
        final_rate *= np.random.uniform(0.7, 1.3)
        return min(max(final_rate, 0.01), 0.35)  # Cap between 1% and 35%

    def _calculate_revenue_with_elasticity(self, budget: float, response_rate: float,
                                         segment_clients: pd.DataFrame) -> float:
        """Calculate revenue with realistic elasticity curves and diminishing returns"""

        if len(segment_clients) == 0 or response_rate == 0:
            return 0.0

        # Base revenue per responding client by income level
        base_revenues = {
            'LOW': 800,
            'MEDIUM': 1500,
            'HIGH': 3200,
            'PREMIUM': 6500
        }

        # Calculate average revenue per client for this segment
        avg_revenue_per_client = 0
        for income_level in segment_clients['income_level'].value_counts().index:
            proportion = segment_clients['income_level'].value_counts()[income_level] / len(segment_clients)
            avg_revenue_per_client += proportion * base_revenues.get(income_level, 1500)

        # Calculate responding clients
        responding_clients = len(segment_clients) * response_rate

        # Apply elasticity curve (diminishing returns)
        # Higher budgets have lower efficiency
        budget_per_client = budget / len(segment_clients)

        if budget_per_client < 50:
            efficiency = 1.2  # High efficiency for small budgets
        elif budget_per_client < 100:
            efficiency = 1.0  # Normal efficiency
        elif budget_per_client < 200:
            efficiency = 0.8  # Reduced efficiency
        else:
            efficiency = 0.6  # Diminishing returns for large budgets

        # Calculate base revenue
        base_revenue = responding_clients * avg_revenue_per_client * efficiency

        # Add sector-specific multipliers
        sector_multipliers = {
            'MEDICAL': 1.4,
            'ADMINISTRATION PUBLIQUE': 1.1,
            'INDUSTRIE': 1.2,
            'COMMERCE': 0.9,
            'SERVICES': 1.0,
            'TRANSPORT': 0.8,
            'AGRICULTURE': 0.7,
            'CONTENTIEUX': 1.3,
            'RECOUVREMENT': 1.1
        }

        sector = segment_clients['sector'].iloc[0] if len(segment_clients) > 0 else 'SERVICES'
        sector_mult = sector_multipliers.get(sector, 1.0)

        final_revenue = base_revenue * sector_mult

        # Add some randomness
        final_revenue *= np.random.uniform(0.85, 1.15)

        return max(final_revenue, 0)

    def generate_validation_report(self, campaigns_df: pd.DataFrame, clients_df: pd.DataFrame) -> Dict:
        """Generate comprehensive data validation report"""

        report = {
            'timestamp': datetime.now().isoformat(),
            'data_quality': {},
            'statistical_distributions': {},
            'correlations': {},
            'business_constraints': {}
        }

        # Data Quality Checks
        report['data_quality'] = {
            'total_campaigns': int(len(campaigns_df)),
            'total_clients': int(len(clients_df)),
            'missing_values': {k: int(v) for k, v in campaigns_df.isnull().sum().to_dict().items()},
            'duplicate_campaigns': int(campaigns_df.duplicated().sum()),
            'date_range': {
                'start': str(campaigns_df['month'].min()),
                'end': str(campaigns_df['month'].max())
            }
        }

        # Statistical Distributions
        report['statistical_distributions'] = {
            'budget_stats': {
                'mean': float(campaigns_df['budget_allocated'].mean()),
                'median': float(campaigns_df['budget_allocated'].median()),
                'std': float(campaigns_df['budget_allocated'].std()),
                'min': float(campaigns_df['budget_allocated'].min()),
                'max': float(campaigns_df['budget_allocated'].max())
            },
            'response_rate_stats': {
                'mean': float(campaigns_df['response_rate'].mean()),
                'median': float(campaigns_df['response_rate'].median()),
                'std': float(campaigns_df['response_rate'].std()),
                'min': float(campaigns_df['response_rate'].min()),
                'max': float(campaigns_df['response_rate'].max())
            },
            'roi_stats': {
                'mean': float(campaigns_df['roi'].mean()),
                'median': float(campaigns_df['roi'].median()),
                'positive_roi_campaigns': int((campaigns_df['roi'] > 0).sum()),
                'negative_roi_campaigns': int((campaigns_df['roi'] <= 0).sum())
            }
        }

        # Correlations
        numeric_cols = ['budget_allocated', 'response_rate', 'revenue_generated', 'cost_per_acquisition', 'roi']
        correlation_matrix = campaigns_df[numeric_cols].corr()
        report['correlations'] = {
            'budget_response_corr': float(correlation_matrix.loc['budget_allocated', 'response_rate']),
            'budget_revenue_corr': float(correlation_matrix.loc['budget_allocated', 'revenue_generated']),
            'response_roi_corr': float(correlation_matrix.loc['response_rate', 'roi'])
        }

        # Business Constraints Validation
        report['business_constraints'] = {
            'reasonable_response_rates': int(((campaigns_df['response_rate'] >= 0.01) &
                                           (campaigns_df['response_rate'] <= 0.35)).sum()),
            'positive_budgets': int((campaigns_df['budget_allocated'] > 0).sum()),
            'reasonable_cpa': int((campaigns_df['cost_per_acquisition'] <= 1000).sum()),
            'seasonal_variation_detected': len(campaigns_df.groupby('month')['budget_allocated'].mean()) > 1
        }

        return report

    def save_datasets(self, output_dir: str = '.') -> Dict[str, str]:
        """Generate and save all datasets"""

        print("🚀 Starting comprehensive marketing dataset generation...")

        # Generate client demographics
        print("📊 Generating client demographics...")
        clients_df = self.generate_client_demographics(n_clients=5000)

        # Generate marketing campaigns
        print("💰 Generating marketing campaigns and budget data...")
        campaigns_df = self.generate_marketing_campaigns(clients_df, n_months=12)

        # Generate validation report
        print("📋 Generating data validation report...")
        validation_report = self.generate_validation_report(campaigns_df, clients_df)

        # Save files
        output_files = {}

        # Save main marketing budget data
        marketing_file = os.path.join(output_dir, 'marketing_budget_data.xlsx')
        campaigns_df.to_excel(marketing_file, index=False)
        output_files['marketing_data'] = marketing_file
        print(f"✅ Saved marketing budget data: {marketing_file}")

        # Save client demographics
        clients_file = os.path.join(output_dir, 'client_demographics.xlsx')
        clients_df.to_excel(clients_file, index=False)
        output_files['client_data'] = clients_file
        print(f"✅ Saved client demographics: {clients_file}")

        # Save validation report
        report_file = os.path.join(output_dir, 'data_validation_report.json')
        import json
        with open(report_file, 'w') as f:
            json.dump(validation_report, f, indent=2)
        output_files['validation_report'] = report_file
        print(f"✅ Saved validation report: {report_file}")

        # Print summary
        print(f"\n🎉 Dataset generation complete!")
        print(f"📈 Generated {len(campaigns_df)} marketing campaigns")
        print(f"👥 Generated {len(clients_df)} client profiles")
        print(f"💵 Total budget allocated: ${campaigns_df['budget_allocated'].sum():,.2f}")
        print(f"💰 Total revenue generated: ${campaigns_df['revenue_generated'].sum():,.2f}")
        print(f"📊 Average ROI: {campaigns_df['roi'].mean():.2%}")

        return output_files


def main():
    """Main execution function"""
    generator = MarketingDataGenerator()
    output_files = generator.save_datasets()

    print(f"\n📁 Output files:")
    for key, filepath in output_files.items():
        print(f"  {key}: {filepath}")


if __name__ == "__main__":
    main()
