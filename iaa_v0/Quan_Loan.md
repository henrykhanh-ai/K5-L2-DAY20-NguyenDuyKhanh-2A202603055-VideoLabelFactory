# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_Quan.xml`
- Annotator B: `cvat_export/team_clip05_N4_Loan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=423 B=361 matched=170
Precision=0.471 Recall=0.402 F1=0.434
Per-class:
  drivable: A=100 B=50 TP=0 P=0.000 R=0.000 F1=0.000
  lane: A=70 B=77 TP=27 P=0.351 R=0.386 F1=0.367
  traffic_light: A=51 B=58 TP=38 P=0.655 R=0.745 F1=0.697
  traffic_sign: A=202 B=176 TP=105 P=0.597 R=0.520 F1=0.556
Attribute Cohen's kappa:
  color: 0.287
  facing: 1.000
  group: 0.402
  kind: undefined
  position: 0.000
  style: undefined
  type: undefined
Mean polyline deviation: 0.00 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 13
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
