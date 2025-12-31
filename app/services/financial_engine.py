import math
from typing import List, Optional, Dict, Literal
from pydantic import BaseModel

# --- Data Models (converted from Types) ---

class RecurringRevenue(BaseModel):
    id: int
    name: str
    initialMonthlyAmount: float
    annualGrowthRates: List[float] = [] # Percentages
    monthlyOverrides: Optional[List[float]] = None
    isCalculated: Optional[bool] = False

class RecurringExpense(BaseModel):
    id: int
    name: str
    type: Literal['Fijo', 'Variable']
    initialMonthlyAmount: float
    growthType: Optional[Literal['annual', 'monthly']] = 'annual'
    monthlyGrowthRate: Optional[float] = 0
    annualGrowthRates: List[float] = [] # Percentages
    monthlyOverrides: Optional[List[float]] = None
    isCalculated: Optional[bool] = False

class BOMItem(BaseModel):
    id: int
    name: str
    costType: Literal['Materia Prima', 'Mano de Obra', 'Otro']
    # Materia Prima
    batchCost: Optional[float] = 0
    batchYield: Optional[float] = 1
    # Mano de Obra
    minutesPerUnit: Optional[float] = 0

class Product(BaseModel):
    id: int
    name: str
    unitsSoldPerMonth: float
    markupPercentage: float
    bomItems: List[BOMItem]
    annualSalesGrowthRates: List[float] = []
    annualVariableCostGrowthRates: List[float] = []
    annualPriceIncreaseRates: List[float] = []

class Position(BaseModel):
    id: int
    title: str
    monthlySalary: float
    count: int = 1

class PayrollConfig(BaseModel):
    positions: List[Position] = []
    dailyMinimumWage: float = 0
    socialChargesRate: float = 0 # Percentage
    vacationDaysPerYear: int = 0
    vacationBonusRate: float = 0 # Percentage
    annualSalaryGrowthRate: float = 0 # Percentage
    temporaryEmployees: int = 0
    temporaryEmployeeSalary: float = 0

class InvestmentItem(BaseModel):
    id: int
    name: str
    amount: float
    category: str

class Asset(BaseModel):
    id: int
    name: str
    initialCost: float
    salvageValue: float
    usefulLifeYears: int
    depreciationMethod: Literal['Línea Recta', 'Saldo Decreciente']

class Loan(BaseModel):
    id: int
    name: str
    principal: float
    annualInterestRate: float
    termMonths: int

class AdvancedConfig(BaseModel):
    products: List[Product] = []

class ProjectData(BaseModel):
    projectDuration: int # In years or months
    taxRate: float
    discountRate: float
    inflationRate: float
    investmentItems: List[InvestmentItem]
    depreciableAssets: List[Asset]
    recurringRevenues: List[RecurringRevenue]
    recurringExpenses: List[RecurringExpense]
    loans: List[Loan]
    payrollConfig: PayrollConfig
    # workingCapitalConfig omitted for brevity or can be added if needed
    advancedConfig: AdvancedConfig

# --- Helper Functions ---

def calculate_single_bom_item_cost(item: BOMItem, daily_minimum_wage: float) -> float:
    if item.costType == 'Mano de Obra' and daily_minimum_wage > 0:
        hourly_rate = daily_minimum_wage / 8
        minute_rate = hourly_rate / 60
        return (item.minutesPerUnit or 0) * minute_rate
    if item.costType == 'Materia Prima' and item.batchYield and item.batchYield > 0:
        return (item.batchCost or 0) / item.batchYield
    return 0

def calculate_irr(cashflows: List[float], max_iterations=200, tolerance=1e-7) -> Optional[float]:
    if not cashflows or cashflows[0] >= 0:
        return None
    
    lower_bound = -0.99
    upper_bound = 5.0
    
    def npv_at_rate(r):
        return sum(val / math.pow(1 + r, i) for i, val in enumerate(cashflows))

    try:
        npv_lower = npv_at_rate(lower_bound)
        npv_upper = npv_at_rate(upper_bound)
    except:
        return None

    if npv_lower * npv_upper > 0:
        return None # No solution in range

    mid_rate = 0
    for _ in range(max_iterations):
        mid_rate = (lower_bound + upper_bound) / 2
        if abs(upper_bound - lower_bound) < tolerance:
            return mid_rate * 100
        
        npv_mid = npv_at_rate(mid_rate)
        if abs(npv_mid) < tolerance:
            return mid_rate * 100
        
        if npv_lower * npv_mid < 0:
            upper_bound = mid_rate
        else:
            lower_bound = mid_rate
            
    return None

def calculate_amortization_schedule(loan: Loan):
    schedule = []
    if loan.principal <= 0 or loan.termMonths <= 0:
        return []
    
    monthly_rate = loan.annualInterestRate / 100 / 12
    remaining_balance = loan.principal
    
    if loan.annualInterestRate == 0:
        monthly_payment = loan.principal / loan.termMonths
    else:
        monthly_payment = loan.principal * (monthly_rate * math.pow(1 + monthly_rate, loan.termMonths)) / (math.pow(1 + monthly_rate, loan.termMonths) - 1)
        
    for month in range(1, loan.termMonths + 1):
        interest = remaining_balance * monthly_rate
        principal_payment = monthly_payment - interest
        remaining_balance -= principal_payment
        
        schedule.append({
            "month": month,
            "payment": monthly_payment,
            "interest": interest,
            "principal": principal_payment,
            "remainingBalance": max(0, remaining_balance) 
        })
    return schedule

# --- Main Logic ---

class FinancialEngine:
    @staticmethod
    def calculate_projections(data: ProjectData, duration_unit: str = 'years'):
        total_months = data.projectDuration * 12 if duration_unit == 'years' else data.projectDuration
        project_duration_years = total_months / 12
        
        # 1. BOM Costs
        bom_item_costs = {}
        for p in data.advancedConfig.products:
            for item in p.bomItems:
                bom_item_costs[item.id] = calculate_single_bom_item_cost(item, data.payrollConfig.dailyMinimumWage)
                
        # 2. Derived Revenues (Product Sales)
        derived_revenues = data.recurringRevenues.copy()
        for p in data.advancedConfig.products:
            initial_bom_cost = sum(bom_item_costs.get(item.id, 0) for item in p.bomItems)
            initial_selling_price = initial_bom_cost * (1 + p.markupPercentage / 100)
            
            derived_revenues.append(RecurringRevenue(
                id=p.id + 10000,
                name=f"Ventas de {p.name}",
                initialMonthlyAmount=p.unitsSoldPerMonth * initial_selling_price,
                annualGrowthRates=p.annualSalesGrowthRates,
                isCalculated=True
            ))
            
        # 3. Derived Expenses (Payroll)
        derived_expenses = data.recurringExpenses.copy()
        total_payroll = sum(pos.monthlySalary * pos.count for pos in data.payrollConfig.positions)
        total_payroll += data.payrollConfig.temporaryEmployees * data.payrollConfig.temporaryEmployeeSalary
        
        if total_payroll > 0:
            vacation_pay = (total_payroll / 30) * data.payrollConfig.vacationDaysPerYear * (data.payrollConfig.vacationBonusRate / 100)
            social_charges = total_payroll * (data.payrollConfig.socialChargesRate / 100)
            total_payroll_cost = total_payroll + (vacation_pay / 12) + social_charges
            
            derived_expenses.append(RecurringExpense(
                id=9001,
                name="Costo de Nómina (Calculado)",
                type="Fijo",
                initialMonthlyAmount=total_payroll_cost,
                growthType="annual",
                monthlyGrowthRate=0,
                annualGrowthRates=[data.payrollConfig.annualSalaryGrowthRate],
                isCalculated=True
            ))
            
        # 4. Depreciation Schedule
        annual_depreciation_schedule = {}
        for asset in data.depreciableAssets:
            annual_depreciation_schedule[asset.id] = []
            book_value = asset.initialCost
            depreciable_amount = asset.initialCost - asset.salvageValue
            accumulated_dep = 0
            
            for y in range(math.ceil(project_duration_years)):
                dep_for_year = 0
                if y < asset.usefulLifeYears and accumulated_dep < depreciable_amount:
                    if asset.depreciationMethod == 'Línea Recta':
                        dep_for_year = depreciable_amount / asset.usefulLifeYears
                    elif asset.depreciationMethod == 'Saldo Decreciente':
                         rate = (1 / asset.usefulLifeYears) * 2
                         dep_for_year = book_value * rate
                
                if accumulated_dep + dep_for_year > depreciable_amount:
                    dep_for_year = depreciable_amount - accumulated_dep
                    
                accumulated_dep += dep_for_year
                book_value -= dep_for_year
                annual_depreciation_schedule[asset.id].append(dep_for_year)
                
        # 5. Loan Schedules
        loan_schedules = {l.id: calculate_amortization_schedule(l) for l in data.loans}
        
        # 6. Monthly Projection Loop
        monthly_breakdown = []
        
        # Helper for multipliers
        def get_annual_multipliers(rates):
            mults = [1.0]
            curr = 1.0
            for y in range(1, math.ceil(project_duration_years)):
                # Use provided rate or default to 0
                rate = (rates[y-1] if y-1 < len(rates) else 0) / 100
                curr *= (1 + rate)
                mults.append(curr)
            return mults
            
        rev_multipliers = {r.id: get_annual_multipliers(r.annualGrowthRates) for r in derived_revenues}
        exp_multipliers = {e.id: get_annual_multipliers(e.annualGrowthRates) for e in derived_expenses}
        prod_sales_mults = {p.id: get_annual_multipliers(p.annualSalesGrowthRates) for p in data.advancedConfig.products}
        prod_cost_mults = {p.id: get_annual_multipliers(p.annualVariableCostGrowthRates) for p in data.advancedConfig.products}
        
        net_initial_investment = sum(i.amount for i in data.investmentItems)
        
        for i in range(total_months):
            year = (i // 12) + 1
            year_idx = year - 1
            month_idx = i % 12
            inflation_mult = math.pow(1 + data.inflationRate / 100, year_idx)
            
            current = {
                "year": year, 
                "month": month_idx + 1, 
                "sales": 0, 
                "variableCosts": 0, 
                "fixedCosts": 0
            }
            
            # Revenues
            for rev in derived_revenues:
                amount = 0
                if year == 1 and rev.monthlyOverrides and len(rev.monthlyOverrides) == 12:
                    amount = rev.monthlyOverrides[month_idx]
                else:
                    base = rev.initialMonthlyAmount
                    if rev.monthlyOverrides and len(rev.monthlyOverrides) == 12:
                        base = sum(rev.monthlyOverrides) / 12
                    
                    growth_mult = rev_multipliers[rev.id][year_idx] if year_idx < len(rev_multipliers[rev.id]) else 1
                    amount = base * growth_mult
                current["sales"] += amount
            
            # Expenses
            for exp in derived_expenses:
                amount = 0
                if year == 1 and exp.monthlyOverrides and len(exp.monthlyOverrides) == 12:
                     amount = exp.monthlyOverrides[month_idx]
                else:
                    base = exp.initialMonthlyAmount
                    if exp.monthlyOverrides and len(exp.monthlyOverrides) == 12:
                        base = sum(exp.monthlyOverrides) / 12
                    
                    spec_growth = 1
                    if exp.growthType == 'monthly':
                        spec_growth = math.pow(1 + (exp.monthlyGrowthRate or 0) / 100, i)
                    else:
                        spec_growth = exp_multipliers[exp.id][year_idx] if year_idx < len(exp_multipliers[exp.id]) else 1
                    
                    amount = base * spec_growth * inflation_mult
                
                if exp.type == 'Fijo':
                    current["fixedCosts"] += amount
                else:
                    current["variableCosts"] += amount
                    
            # Product Variable Costs
            for p in data.advancedConfig.products:
                sales_growth = prod_sales_mults[p.id][year_idx] if year_idx < len(prod_sales_mults[p.id]) else 1
                cost_growth = prod_cost_mults[p.id][year_idx] if year_idx < len(prod_cost_mults[p.id]) else 1
                
                # Calculate current BOM Cost
                unit_bom_cost = 0
                for item in p.bomItems:
                    base_cost = bom_item_costs.get(item.id, 0)
                    unit_bom_cost += base_cost * cost_growth * inflation_mult
                
                current["variableCosts"] += p.unitsSoldPerMonth * unit_bom_cost * sales_growth

            # Income Statement
            current["grossProfit"] = current["sales"] - current["variableCosts"]
            current["operatingExpenses"] = current["fixedCosts"]
            
            current["monthlyDepreciation"] = sum((annual_depreciation_schedule[a.id][year_idx] if year_idx < len(annual_depreciation_schedule[a.id]) else 0) / 12 for a in data.depreciableAssets)
            
            current["ebitda"] = current["grossProfit"] - current["operatingExpenses"]
            current["ebit"] = current["ebitda"] - current["monthlyDepreciation"]
            
            current["monthlyInterest"] = sum((loan_schedules[l.id][i]['interest'] if i < len(loan_schedules[l.id]) else 0) for l in data.loans)
            
            current["ebt"] = current["ebit"] - current["monthlyInterest"]
            current["taxes"] = max(0, current["ebt"] * (data.taxRate / 100))
            current["netIncome"] = current["ebt"] - current["taxes"]
            
            # Cash Flow
            monthly_principal = sum((loan_schedules[l.id][i]['principal'] if i < len(loan_schedules[l.id]) else 0) for l in data.loans)
            
            current["netCashFlow"] = current["netIncome"] + current["monthlyDepreciation"] - monthly_principal
            
            monthly_breakdown.append(current)

        # 7. Annual Summaries
        annual_summaries = []
        for y in range(1, math.ceil(project_duration_years) + 1):
            year_months = [m for m in monthly_breakdown if m["year"] == y]
            
            summary = {"year": y}
            summary["incomeStatement"] = {
                "sales": sum(m["sales"] for m in year_months),
                "fixedCosts": sum(m["operatingExpenses"] for m in year_months),
                "variableCosts": sum(m["variableCosts"] for m in year_months),
                "grossProfit": sum(m["grossProfit"] for m in year_months),
                "netIncome": sum(m["netIncome"] for m in year_months),
                "taxes": sum(m["taxes"] for m in year_months),
                 # Add other fields as needed
            }
            
            annual_dep = sum(m["monthlyDepreciation"] for m in year_months)
            
            loan_principal_repayment = 0
            for l in data.loans:
                start_m = (y-1) * 12
                end_m = start_m + 12
                sched = loan_schedules[l.id]
                loan_principal_repayment += sum(row['principal'] for row in sched[start_m:end_m] if row)

            salvage_value = sum(a.salvageValue for a in data.depreciableAssets) if y == math.ceil(project_duration_years) else 0
            
            net_cash_flow = summary["incomeStatement"]["netIncome"] + annual_dep - loan_principal_repayment + salvage_value
            
            summary["cashFlow"] = {
                "netCashFlow": net_cash_flow,
                "annualPrincipalRepayment": loan_principal_repayment,
                "salvageValue": salvage_value
            }
            
            annual_summaries.append(summary)
            
        # 8. Metrics (NPV, IRR, ROI)
        annual_cash_flows = [-net_initial_investment] + [s["cashFlow"]["netCashFlow"] for s in annual_summaries]
        
        npv_val = sum(val / math.pow(1 + data.discountRate / 100, i) for i, val in enumerate(annual_cash_flows))
        irr_val = calculate_irr(annual_cash_flows)
        
        roi_val = None
        if net_initial_investment > 0:
             total_net_income = sum(s["incomeStatement"]["netIncome"] for s in annual_summaries)
             roi_val = (total_net_income / net_initial_investment) * 100
             
        return {
            "monthlyBreakdown": monthly_breakdown,
            "annualSummaries": annual_summaries,
            "metrics": {
                "npv": npv_val,
                "irr": irr_val,
                "roi": roi_val,
                "initialInvestment": net_initial_investment
            }
        }
