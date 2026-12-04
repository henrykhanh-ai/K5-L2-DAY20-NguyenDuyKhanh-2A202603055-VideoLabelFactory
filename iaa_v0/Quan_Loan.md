# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_Quan.xml`
- Annotator B: `cvat_export/team_clip05_N4_Loan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=619 B=361 matched=225
Precision=0.623 Recall=0.363 F1=0.459
Per-class:
  drivable: A=231 B=50 TP=50 P=1.000 R=0.216 F1=0.356
  lane: A=109 B=77 TP=32 P=0.416 R=0.294 F1=0.344
  traffic_light: A=51 B=58 TP=38 P=0.655 R=0.745 F1=0.697
  traffic_sign: A=228 B=176 TP=105 P=0.597 R=0.461 F1=0.520
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.402
  facing: 1.000
  group: 0.402
  kind: undefined
  position: 0.794
  style: 0.000
  type: undefined
Mean polyline deviation: 0.83 px
ID mapping disagreements (proxy): 2
Attribute transitions (unverified flicker proxy): 21
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
