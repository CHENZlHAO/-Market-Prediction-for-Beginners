"""
Expected Value (EV) Calculator - Core Logic

Mathematical Formula:
EV = (P_real × Max_Profit) - ((1 - P_real) × Max_Loss)

Simplified formula after algebraic reduction (for 1 USD contract):
EV = P_real - Current_Ask_Price

Where:
- P_real: AI-estimated real probability (0 to 1)
- Current_Ask_Price: Market price for YES contract (0 to 1)
- Max_Profit = (1 - Current_Ask_Price)
- Max_Loss = Current_Ask_Price

Decision:
- EV > 0: Positive expected value (recommended to buy)
- EV ≤ 0: Negative expected value (not recommended)
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class EVResult:
    p_real: float           # AI-estimated real probability (0-1)
    implied_probability: float  # Market implied probability (0-1)
    current_ask_price: float    # Current YES price
    max_profit: float
    max_loss: float
    ev: float
    fee_adjusted_ev: float
    is_positive_ev: bool
    recommendation: str
    confidence_level: str


class EVCalculator:
    """
    Expected Value calculator for prediction market binary options
    """
    
    def __init__(self, fee_percentage: float = 0.02):
        self.fee_percentage = fee_percentage
    
    def calculate(
        self,
        p_real: float,
        current_ask_price: float,
        fee_adjust: bool = True
    ) -> EVResult:
        """
        Calculate Expected Value for a YES contract
        
        Args:
            p_real: AI-estimated real probability (0-100 or 0-1)
            current_ask_price: Current best ask price for YES contract (0-1)
            fee_adjust: Whether to subtract platform fees from EV
            
        Returns:
            EVResult with complete calculation breakdown
        """
        # Normalize percentage input (if given as 0-100, convert to 0-1)
        if p_real > 1:
            p_real = p_real / 100.0
        
        # Implied probability is just the current ask price
        implied_probability = current_ask_price
        
        # Calculate max profit and loss
        # For a 1 USD contract:
        # If you buy YES at price P:
        # - If YES wins: profit = (1 - P)
        # - If YES loses: loss = P
        max_profit = 1.0 - current_ask_price
        max_loss = current_ask_price
        
        # Core EV formula: EV = (P_real × Max_Profit) - ((1 - P_real) × Max_Loss)
        ev = (p_real * max_profit) - ((1 - p_real) * max_loss)
        
        # Simplified formula verification (should be same result):
        # ev = p_real - current_ask_price
        # The identity holds: (p * (1-p_yes)) - ((1-p) * p_yes) = p - p_yes
        
        # Fee adjustment: platform takes percentage of profit
        if fee_adjust:
            fee_amount = current_ask_price * self.fee_percentage
            fee_adjusted_ev = ev - fee_amount
        else:
            fee_adjusted_ev = ev
        
        # Decision logic
        is_positive_ev = fee_adjusted_ev > 0
        
        if is_positive_ev:
            if fee_adjusted_ev > 0.05:
                recommendation = "STRONG_BUY"
                confidence_level = "HIGH"
            else:
                recommendation = "BUY"
                confidence_level = "MEDIUM"
        else:
            if fee_adjusted_ev < -0.05:
                recommendation = "STRONG_SELL" if current_ask_price > 0 else "AVOID"
                confidence_level = "HIGH"
            else:
                recommendation = "AVOID"
                confidence_level = "MEDIUM"
        
        return EVResult(
            p_real=p_real,
            implied_probability=implied_probability,
            current_ask_price=current_ask_price,
            max_profit=max_profit,
            max_loss=max_loss,
            ev=ev,
            fee_adjusted_ev=fee_adjusted_ev,
            is_positive_ev=is_positive_ev,
            recommendation=recommendation,
            confidence_level=confidence_level
        )
    
    def extract_implied_probability_from_price(self, price: float) -> float:
        """
        Extract implied probability from YES contract price
        In binary prediction markets, price directly equals implied probability
        (ignoring fees for simplicity)
        """
        return price
    
    @staticmethod
    def format_probability(prob: float) -> str:
        """Format probability as percentage string"""
        return f"{prob * 100:.1f}%"
