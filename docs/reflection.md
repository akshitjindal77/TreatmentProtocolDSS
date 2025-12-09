# Reflection on the Integrated Decision Support System (Assignments 1-3)

## 1. Introduction

This project represents the culmination of three progressive stages of decision support system development, beginning with a multi-criteria model (Assignment 1), extending into predictive and prescriptive analytics (Assignment 2), and concluding with uncertainty quantification, scenario analysis, sensitivity testing, and system integration (Assignment 3).
The final system is a unified analytical tool designed to support healthcare decision makers in evaluating treatment protocols, forecasting patient demand, allocating constrained resources, and understanding how uncertainty influences recommendations.

Across these assignments, the guiding objective was not only to implement the required analytical techniques but also to ensure that the system functioned as a coherent, interpretable, and defensible decision-support workflow. This reflection discusses the development process, methodological choices, challenges encountered, and insights gained from integrating various analytical components.

## 2. Evolution of the System Across Assignments

### 2.1 Assignment 1: Multi-Criteria Decision Model

The project began with the development of a Multi-Criteria Decision Model (MCDM) to evaluate treatment protocols based on efficacy, cost, and other qualitative attributes. The primary task was to translate subjective importance weights into a structured scoring mechanism.
Key lessons from Assignment 1 included:

- The importance of normalization when comparing heterogeneous criteria
- How weight selection influences ranking outcomes
- The benefit of visualizations (bar charts, bubble charts) for interpreting trade-offs

Although simple, the MCDM created the foundational logic for understanding treatment trade-offs, which later became part of the optimization model in Assignment 2.

### 2.2 Assignment 2: Predictive and Prescriptive Analytics

Assignment 2 introduced two major components: predictive modeling and optimization.

Demand Forecasting

A Linear Regression model was trained on historical patient demand (1980-2024). The model produced:

- A strong Rı value on the test split
- A clear upward trend in demand
- Forecasts for the next 3 years

This predictive component shifted the system from purely evaluative to forward-looking, enabling proactive planning.

Optimization with Linear Programming

The prescriptive component required formulating a cost-minimizing allocation model subject to:

- Budget constraints
- Staff-hour limits
- Bed-day capacity

This stage demonstrated the complexity of real-world decision environments. Small changes in demand or cost parameters can drastically change which constraints become binding. The optimization results also highlighted the difference between feasible and infeasible scenarios-an insight that became critical in Assignment 3.

### 2.3 Assignment 3: Uncertainty, Scenarios, Sensitivity, and System Integration

Assignment 3 shifted focus from model building to decision robustness and interpretability. The goal was no longer just to produce predictions and allocations but to provide clarity about how confident those recommendations are and what factors drive variation in outcomes.

This final stage added three new analytical layers:

Prediction interval estimation

Scenario analysis

Sensitivity analysis and tornado charting

Together, these components transformed the DSS from a deterministic tool into an uncertainty-aware, decision-oriented system.

## 3. Uncertainty and Confidence in Recommendations

One of the most important concepts emphasized in Assignment 3 is that predictions are not perfect, and decision makers must understand the range of possible outcomes rather than a single numerical forecast.
In the forecasting model, prediction intervals were calculated using the regression design matrix and variance of residuals. Although the resulting intervals were narrow-reflecting stable historical patterns-they nevertheless illustrate key ideas:

- Even small variability creates uncertainty in future demand
- Confidence intervals support better risk management
- Decision makers can plan for both optimistic and pessimistic patient volumes

The project reinforced that uncertainty is an essential component of responsible analytics, especially in healthcare where underestimating demand can lead to resource shortages.

## 4. Scenario Analysis: Exploring Alternative Futures

Scenario analysis allowed the DSS to simulate system behavior under multiple demand assumptions, such as:

- Best-case
- Mid-low
- Baseline
- Mid-high
- Worst-case

Each scenario was passed through the optimization model, producing a five-row comparative table and a bar chart illustrating total system cost.

Key insights from scenario testing:

- Higher demand increases total cost non-linearly, because more protocols become binding at capacity limits
- Staff and bed utilization rise significantly in high-demand scenarios, indicating potential operational bottlenecks
- Worst-case scenarios often exceed certain resource capacities, suggesting that additional staff or budget may be required to maintain service levels

Scenario analysis helped demonstrate the system's ability to handle uncertainty not only in forecasts but also in decision-making contexts.

## 5. Sensitivity Analysis: Understanding Model Drivers

Sensitivity analysis required systematically varying major parameters:

- Annual budget
- Staff-hour capacity
- Bed-day capacity
- Staff-hour unit cost
- Bed-day unit cost
- Forecasted demand

Each parameter was tested at high and low deviations (typically ñ10%), and the optimizer was run again.
The results were then visualized using a tornado chart, which ranks parameters based on their effect on total cost.

Key findings:

- Cost parameters (especially staff-hour cost) had the largest marginal effect on system cost
- Capacity constraints (staff and bed availability) affected cost only when binding
- Budget changes had limited impact unless the system was very close to the budget boundary
- Demand variability created the widest cost swings, reinforcing the importance of accurate forecasting

The tornado chart provided an intuitive visual summary, enabling quick identification of the most influential variables.

## 6. Integration and System Coherence

A major requirement of Assignment 3 was ensuring that all analytical components formed a cohesive workflow rather than isolated scripts.
The final Streamlit application demonstrates this integration clearly through a multi-tab interface where each tab builds on the previous one:

- Protocol scoring (A1)
- Forecasting (A2)
- Optimization (A2)
- Uncertainty (A3)
- Scenario analysis (A3)
- Sensitivity analysis (A3)

Coherence achievements:

- Forecasts directly feed into optimization
- Optimization outputs are reused for scenario and sensitivity tests
- All computations reference the same cost, capacity, and protocol datasets
- The interface guides users sequentially through the decision-making process
- Uncertainty and robustness analysis enhance confidence in final recommendations

The system now operates as a single, integrated DSS rather than a collection of models.

## 7. Challenges Encountered

Technical Challenges

Implementing prediction intervals required careful handling of the regression design matrix

Ensuring consistent parameter handling across optimization, scenarios, and sensitivity tests

Avoiding redundant code in the Streamlit UI

Managing feasibility issues for extreme scenarios

Conceptual Challenges

Balancing interpretability with analytical rigor

Deciding which parameters were meaningful to vary in sensitivity analysis

Recognizing when constraints were binding and how that influenced optimization results

These challenges contributed significantly to the learning experience, leading to deeper insights into both modeling and decision-support design.

## 8. What I Learned

This project offered several important lessons:

- Decision support systems require more than correct calculations; they must support interpretation and action.
- Uncertainty quantification is essential, even when predictions seem reliable.
- Scenario analysis reveals model behavior under stress, identifying vulnerabilities.
- Sensitivity analysis builds trust by showing which parameters matter most.
- Integration and usability are as important as technical sophistication.

Most importantly, this project demonstrated how predictive and prescriptive analytics intersect in real-world planning environments.

## 9. Conclusion

The final Decision Support System integrates scoring, forecasting, optimization, uncertainty quantification, and robustness testing into a unified analytical framework. It supports healthcare administrators by:

- Ranking treatment protocols
- Forecasting demand realistically
- Allocating limited resources optimally
- Communicating uncertainty transparently
- Providing scenario-based and sensitivity-driven insights

The system is technically sound, interpretable, and extensible. It successfully meets the requirements of Assignments 1-3 and demonstrates a complete, end-to-end decision-support workflow.
