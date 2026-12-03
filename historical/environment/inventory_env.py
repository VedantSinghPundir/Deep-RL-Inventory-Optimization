import gymnasium as gym
import numpy as np
from environment.demand_generator import generate_demand

class InventoryEnv(gym.Env):

    def __init__(self, demand_scenario="stationary"):
        super().__init__()

        valid_scenarios = (
            "stationary",
            "overdispersed",
            "seasonal_shock",
            "empirical"
            )
        if demand_scenario not in valid_scenarios:
            raise ValueError(
                f"Unknown demand scenario: {demand_scenario}"
            )
        self.demand_scenario = demand_scenario
        # cycle length of the two cyclic time features: 30 (original scenarios) or 7 (empirical)
        self.cycle_period = 7 if demand_scenario == "empirical" else 30

        self.horizon = 90
        self.lead_time = 2
        self.initial_inventory = 40

        self.selling_price = 20.0
        self.order_cost = 10.0
        self.holding_cost = 0.5
        self.shortage_cost = 5.0

        self.action_space = gym.spaces.Discrete(41)

        self.observation_space = gym.spaces.Box(
            low=-np.inf,
            high=np.inf,
            shape=(12,),
            dtype=np.float32
        )

    def _get_obs(self):
        # Scale inventory and pending order
        inventory = self.inventory / 100.0
        pending = self.pending_order / 40.0

        # Scale demand history
        history = np.array(
            self.demand_history,
            dtype=np.float32
        ) / 40.0

        # Time features
        time_fraction = self.day / self.horizon
        seasonal_sin = np.sin(2 * np.pi * self.day / self.cycle_period)
        seasonal_cos = np.cos(2 * np.pi * self.day / self.cycle_period)

        return np.array(
            [
                inventory,
                pending,
                *history,
                time_fraction,
                seasonal_sin,
                seasonal_cos
            ],
            dtype=np.float32
        )

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)

        self.fixed_demands = None
        if options is not None and "fixed_demands" in options:
            demands = np.asarray(options["fixed_demands"])

            if demands.shape != (self.horizon,):
                raise ValueError(
                    f"Expected {self.horizon} demand values, "
                    f"received shape {demands.shape}"
                )
            if(
                not np.all(np.isfinite(demands))
                or np.any(demands < 0)
                or np.any(demands != np.floor(demands))
            ):
                raise ValueError("Demand values must be nonnegative integers.")
            self.fixed_demands = demands.astype(np.int64)                
        self.day = 0
        self.inventory = self.initial_inventory
        self.pending_order = 0
        self.demand_history = [0] * 7
        if self.fixed_demands is not None:
            self.episode_demands = self.fixed_demands.copy()
        else:
            if seed is not None:
                demand_seed = int(seed)
            else:
                demand_seed = int(
                    self.np_random.integers(0, 2**32)
                )
            self.episode_demands = generate_demand(
                scenario=self.demand_scenario,
                horizon=self.horizon,
                seed=demand_seed
            )
        observation = self._get_obs()

        return observation, {}
    
    def step(self,action):
        if self.day >=self.horizon:
            raise RuntimeError("Episode finished. Call reset().")
        # 1. Validate the proposed action
        if not self.action_space.contains(action):
            raise ValueError(f"Invalid order quantity: {action}")
        action = int(action)

        # Block orders that cannot arrive before day 90
        
        executed_q = (
        action
        if self.day + self.lead_time < self.horizon
        else 0
        )

        # 2. Sample today's demand using Gymnasium's seeded RNG
        # if self.fixed_demands is not None:
        #     demand = int(self.fixed_demands[self.day])
        # else:
        #     demand = int(self.np_random.poisson(20))
        demand = int(self.episode_demands[self.day])

        # 3. Calculate sales and shortages
        sales = min(self.inventory, demand)
        unmet = max(0, demand - self.inventory)
        remaining = self.inventory - sales

        # 4. Calculate daily reward
        reward = (self.selling_price*sales - self.order_cost*executed_q - self.holding_cost*remaining - self.shortage_cost*unmet)

        # 5. Advance the delivery pipeline
        self.inventory = remaining + self.pending_order
        self.pending_order = executed_q

        # 6. Update demand history and time
        self.demand_history = [demand, *self.demand_history[:6]]
        self.day +=1

        # 7. Check whether the 90-day episode is finished
        terminated = self.day >= self.horizon
        truncated = False
        
        observation = self._get_obs()
        
        # Detailed diagnostics for later evaluation
        info = {
            "demand": demand,
            "sales": sales,
            "unmet": unmet,
            "end_inventory": remaining,
            "executed_order": executed_q,
            "reward": float(reward),
            }
        return observation, float(reward), terminated, truncated, info  