# Controlled refinements

## Absolute prediction and shape learning

![Controlled real-only refinements](controlled_refinements.png)

Each bar shows the average absolute prediction error across five held-out barrels, with each barrel given equal influence. Shorter bars mean better predictions. Blue bars keep ethylene in its original units and change only how time enters Ridge regression. Green bars separate shape from amplitude. The gold bar keeps that shape method but changes its training weights so small curves no longer gain extra influence merely because their targets were divided by small scales.

Physical-error weighting improves the shape method, but it still trails the simpler absolute model. Searching more amplitude settings and adding time terms do not improve the real-only benchmark. All settings are chosen using inner training barrels; none of these bars uses a hidden test maximum. These are exploratory comparisons on the same previously examined harvest.

## Capacity refinement on each held-out barrel

![Capacity refinement](capacity_holdouts.png)

Black dots are the original measurements. The orange dashed curve uses the published eight-state model. The teal curve keeps those equations and changes only ethylene-production capacity, fitted using the other barrels. The blue dotted curve adds Ridge learning and simulated training values around that training-fitted capacity. All three use only chamber gas markers available by each assay.

Each panel has its own vertical scale so the low-emission cool curves remain visible. Lines connect predictions at the original assay days; they do not add observations or establish unseen peaks. The capacity-only mechanism has the lowest overall absolute error, but T03 becomes worse. The ML layer does not improve on this simpler mechanism. The published fixed terms still come from this study, so these curves do not show independent harvest validation.

## Where the capacity gain holds and fails

![Capacity tradeoffs](capacity_tradeoffs.png)

The left panel compares the two mechanisms one barrel at a time. A bar below zero means fitting capacity reduced that barrel's absolute error. Four barrels improve; T03 worsens. The right panel changes the question: both barrels at one temperature are now absent from fitting. Capacity fitting helps at 5 and 10 °C but worsens the 20 °C holdout. A gain when holding out one treatment combination therefore does not establish reliable transfer to an unseen temperature.

The overall one-barrel score falls from 0.169642 to 0.160794 nmol/kg/s, but root mean squared error rises from 0.209199 to 0.215233 and the model underpredicts more. Those tradeoffs keep the result from being a broad claim of improvement.
