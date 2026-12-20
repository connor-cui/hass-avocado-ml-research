# EBS Check 1 draft: research question, plan and literature review

DRAFT for Connor to read. Nothing here has been pasted into the EBS research document (except the final question line, added 18 Dec at Connor's request) or emailed.

---

## Part 1.1: Interests and fields

| # | Interest | Field(s) |
|---|---|---|
| 1 | How fruit ripens after harvest, and why some batches ripen faster than others | Mathematical biology; Systems biology |
| 2 | Using AI to speed up scientific modeling | Machine learning in biology |
| 3 | Knowing how certain a model's answer is | Biostatistics |

---

## Part 1.2: Candidate questions

1. When during the climacteric does ethylene carry the most information about avocado ripening kinetics, and can a simulation-trained neural network use this to design a shorter sampling schedule that estimates a 'Hass' batch's ripening parameters as precisely as the full published schedule? (chosen)
2. How does storage temperature (5, 10 or 20 °C) change which days of ethylene measurement are most informative about a 'Hass' avocado batch's climacteric timing?
3. Which of four ripening parameters (ethylene production capacity, gas diffusion, climacteric rate and starting climacteric fraction) can be estimated from a single batch's ethylene curve, and which stay uncertain under every sampling schedule?
4. Does a neural network's reported uncertainty correctly flag avocado batches whose ripening parameters it cannot estimate reliably?

Most exciting: question 1, because it combines the biology (which ripening phase reveals which process) with an AI tool that makes the search possible.
Most realistic by spring: questions 1 and 2, because the model, data and network code already exist. Questions 2 and 3 are part of the plan for question 1.

---

## Part 1.3: Polishing the question

| Check | Yes/No/Maybe | Notes |
|---|---|---|
| Specificity | Yes | Names the fruit ('Hass' avocado), the measurement (ethylene release), the four model parameters, the temperatures (5, 10 and 20 °C) and the comparison (the published sampling schedule). |
| Answerability | Yes | The published study has 10 avocado batches with 4 to 7 ethylene readings each, and the published model can simulate any number of extra batches with known parameters. |
| Measurability | Yes | Precision is measured as the width of each parameter's 90% interval. Hypothesis: three well-timed readings give intervals no more than 10% wider than the published 4 to 7 readings. |
| Openness | Yes | I found no study that uses a simulation-trained neural network to choose ethylene sampling times for fruit. The published avocado study used a fixed schedule. |
| Worthwhileness | Yes | Ethylene measurement takes lab time and equipment. Knowing which moments matter would make ripening experiments cheaper and show which ripening processes an experiment can and cannot detect. |
| Feasibility | Yes | The simulator, data and neural network code already exist from my Georgia Tech work, and each network estimate takes about 8 milliseconds on a laptop. |

**Final question:** When during the climacteric does ethylene carry the most information about avocado ripening kinetics, and can a simulation-trained neural network use this to design a shorter sampling schedule that estimates a 'Hass' batch's ripening parameters as precisely as the full published schedule?

---

## Project idea (one paragraph)

Avocados are climacteric fruit. After harvest they release a little ethylene, then switch on a burst of ethylene production that drives ripening. Researchers estimate how a batch ripens by measuring this ethylene over several days and fitting a mathematical model to the curve. But not every reading is equally useful. A reading taken while ethylene is flat says little, while a reading during the climacteric rise may pin down how fast ripening switched on. I will use a neural network trained on simulated avocado batches, which estimates a batch's ripening parameters and their uncertainty in milliseconds, to map how much each day of measurement reveals about each ripening process. Then I will search for the shortest schedule that estimates the parameters as precisely as the published one.

---

## Research plan

### Data
- **Real data:** ethylene release from 10 batches of 'Hass' avocado stored at 5, 10 or 20 °C, from Gwanpua, Qian and East (2018), Postharvest Biology and Technology. Each batch has 4 to 7 readings, taken between day 2 and day 25. The values were digitized from the published figures.
- **Simulated data:** the published eight-state ripening model from the same paper, used unchanged. It simulates ethylene release for any batch once four parameters are set: ethylene production capacity, gas diffusion rate, climacteric rate and the starting climacteric fraction (how far into ripening the batch already is).

### Methods
1. **Simulate training batches.** Draw the four parameters from ranges around the published values, simulate each batch's daily ethylene from day 0 to day 25 at 5, 10 and 20 °C, and add measurement noise.
2. **Train the neural network.** Train a mixture density network (a type of neural posterior estimator) that takes ethylene readings on any chosen set of days, plus the storage temperature, and returns the probability distribution of the four parameters. Readings on days not in the schedule are hidden from the network during training, so one network can handle every schedule.
3. **Check the network is honest.** Use simulation-based calibration on 1,000 new simulated batches: a 90% interval should contain the true value about 90% of the time. For a few schedules, compare the network with the slower exact method (Markov chain Monte Carlo).
4. **Map the information over time.** For each storage temperature and each day from 0 to 25, measure how much one reading on that day narrows each parameter's 90% interval, averaged over 500 simulated batches. This shows which ripening phase (before the rise, the rise, the peak or the decline) reveals which parameter.
5. **Search for the best short schedule.** Test every three-reading schedule (2,600 combinations of days), and build longer schedules by adding the most informative reading one at a time. Compare against four baselines: the published schedule, evenly spaced readings, random readings, and a schedule chosen with Fisher information, the standard non-AI method for experimental design.
6. **Test on the real batches.** For each of the 10 real batches, keep only the readings closest to the best short schedule and compare the network's estimate with its estimate from all of that batch's readings.

### How I will measure success
- **Precision:** width of each parameter's 90% interval, and how much it shrinks compared with knowing nothing (posterior contraction).
- **Reliability:** coverage of the 90% intervals in simulation-based calibration (target 85 to 95%).
- **Real-data agreement:** shift in each parameter's estimate between the short schedule and the full schedule on the 10 real batches.

### Expected findings (hypotheses)
- Readings during the climacteric rise will carry most of the information about the climacteric rate and the starting climacteric fraction.
- At 5 °C the informative window will come later and be longer than at 20 °C, because ripening is slower in the cold.
- The gas diffusion rate will stay uncertain under most schedules, because it changes the curve only slightly. If no schedule pins it down, this kind of experiment cannot measure it.
- A three-reading schedule focused on the rise will give intervals no more than 10% wider than the published schedule.

### Limitations
- The real data are 10 batches from one laboratory, digitized from published figures.
- The schedule search assumes the published model describes avocado ripening correctly. Results are design recommendations tested in simulation and on the 10 batches, not a new experiment.
- For 5 of the 10 batches, the ethylene level in the storage chamber over time was not reported, so I use the paper's stated conditions as an assumption.
- In my earlier work, a similar network did not transfer to a different avocado study, so conclusions apply to experiments like the published one.

### Tools
Python with PyTorch (neural network), SciPy (solving the model equations) and NumPy, on a laptop. Code will be in a version-controlled repository for the March code submission.

### Timeline
| Dates | Work |
|---|---|
| Dec 19 to Jan 10 | Literature review; set up the simulator and the masked training data |
| Jan 11 to Feb 7 | Train the network; simulation-based calibration and exact-method checks |
| Feb 8 to Mar 5 | Information maps, schedule search and baselines; real-batch test |
| Mar 12 | Check 2: 250-word abstract and all code |
| Mar 13 to Apr 9 | Figures and poster draft (Check 3 on Apr 9) |
| Apr 25 | Symposium |

---

## Part 3.2: Keywords

1. climacteric ethylene
2. 'Hass' avocado ripening model
3. simulation-based inference
4. neural posterior estimation
5. Bayesian optimal experimental design
6. practical identifiability
7. sampling schedule

Example searches: ("simulation-based inference" OR "neural posterior estimation") AND "experimental design"; avocado AND ethylene AND model; "practical identifiability" AND "experimental design".

---

## Part 3.2: Sources (AMA format)

1. Gwanpua SG, Qian Z, East AR. Modelling ethylene regulated changes in 'Hass' avocado quality. *Postharvest Biol Technol*. 2018;136:12-22. doi:10.1016/j.postharvbio.2017.10.002
2. McMurchie EJ, McGlasson WB, Eaks IL. Treatment of fruit with propylene gives information about the biogenesis of ethylene. *Nature*. 1972;237(5352):235-236. doi:10.1038/237235a0
3. Cranmer K, Brehmer J, Louppe G. The frontier of simulation-based inference. *Proc Natl Acad Sci U S A*. 2020;117(48):30055-30062. doi:10.1073/pnas.1912789117
4. Tejero-Cantero A, Boelts J, Deistler M, et al. sbi: a toolkit for simulation-based inference. *J Open Source Softw*. 2020;5(52):2505. doi:10.21105/joss.02505
5. Rainforth T, Foster A, Ivanova DR, Bickford Smith F. Modern Bayesian experimental design. *Stat Sci*. 2024;39(1):100-114. doi:10.1214/23-STS915
6. Kreutz C, Timmer J. Systems biology: experimental design. *FEBS J*. 2009;276(4):923-942. doi:10.1111/j.1742-4658.2008.06843.x
7. Raue A, Kreutz C, Maiwald T, et al. Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood. *Bioinformatics*. 2009;25(15):1923-1929. doi:10.1093/bioinformatics/btp358
8. Defraeye T, Shrivastava C, Berry T, et al. Digital twins are coming: will we need them in supply chains of fresh horticultural produce? *Trends Food Sci Technol*. 2021;109:245-258. doi:10.1016/j.tifs.2021.01.025

What each is for: 1 is the model and data; 2 is the classic evidence for the two systems of ethylene production in climacteric fruit; 3 and 4 explain simulation-based inference and the software; 5 and 6 cover experimental design in statistics and in systems biology (6 is the non-AI baseline approach); 7 is how to tell which parameters data can measure; 8 shows why fast fruit models matter for the supply chain.

---

## Part 3.4: Annotated bibliography

1. Gwanpua SG, Qian Z, East AR. Modelling ethylene regulated changes in 'Hass' avocado quality. *Postharvest Biol Technol*. 2018;136:12-22. doi:10.1016/j.postharvbio.2017.10.002

This study built a mathematical model of 'Hass' avocado ripening that links ethylene to changes in fruit quality. The model has eight state variables. Ethylene production depends on how much of the fruit has become climacteric, and ethylene in turn speeds up that transition, creating a feedback loop. The climacteric fruit then activates the enzymes that soften the flesh and change the skin color. Temperature acts through Arrhenius equations on the gas diffusion, climacteric, softening and color rates, while the production capacity itself was given no temperature term. The authors calibrated the model on batches from a 2017 New Zealand harvest stored in barrels at 5, 10 and 20 °C, and published the fitted parameters with their uncertainties. This paper is central to my project because its model is my simulator and its batches are my real data. Its main weakness for my question is that each batch had only 4 to 7 ethylene readings on a fixed schedule, and the paper does not ask whether those readings were enough to pin down each parameter, which is the gap my project tests.

2. Rainforth T, Foster A, Ivanova DR, Bickford Smith F. Modern Bayesian experimental design. *Stat Sci*. 2024;39(1):100-114. doi:10.1214/23-STS915

This review explains how to choose experiments that will teach us the most about unknown quantities. The central idea is expected information gain: how much an experiment is expected to shrink our uncertainty, averaged over everything the result could turn out to be. The authors describe why this was long too slow to compute for realistic models, and how recent methods, including neural networks trained on simulations, made it practical. They also discuss open problems, such as designs that are optimal only if the model is correct. It is a review rather than an experiment, so it gives no biological results, but it gives me the vocabulary and the standard measures for my schedule search. Its warning about wrong models is why I test my best schedule on the real avocado batches, not only on simulations.

---

## Draft reply to the EBS welcome email (not sent)

To: Reply all on the "[Action needed] - Welcome to EBS" email (Adrian Chan, with Avni Murarka cc'd)

> Hi Adrian and Avni,
>
> Sorry for the late reply. I decided to come up with my own research question. It's now in my research document, along with my research plan and literature review:
>
> When during the climacteric does ethylene carry the most information about avocado ripening kinetics, and can a simulation-trained neural network use this to design a shorter sampling schedule that estimates a 'Hass' batch's ripening parameters as precisely as the full published schedule?
>
> Avni, I'd appreciate any feedback before I start.
>
> Best,
> Connor
