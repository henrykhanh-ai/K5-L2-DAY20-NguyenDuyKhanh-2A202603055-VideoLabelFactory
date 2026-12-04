# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_Khanh.xml`
- Annotator B: `cvat_export/team_clip05_N4_Loan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=433 B=361 matched=229
Precision=0.634 Recall=0.529 F1=0.577
Per-class:
  drivable: A=91 B=50 TP=50 P=1.000 R=0.549 F1=0.709
  lane: A=74 B=77 TP=18 P=0.234 R=0.243 F1=0.238
  traffic_light: A=51 B=58 TP=41 P=0.707 R=0.804 F1=0.752
  traffic_sign: A=217 B=176 TP=120 P=0.682 R=0.553 F1=0.611
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.307
  facing: 1.000
  group: -0.093
  kind: undefined
  position: 1.000
  style: 0.000
  type: undefined
Mean polyline deviation: 3.41 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 4
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
