# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Loan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=379 B=361 matched=165
Precision=0.457 Recall=0.435 F1=0.446
Per-class:
  drivable: A=100 B=50 TP=0 P=0.000 R=0.000 F1=0.000
  lane: A=44 B=77 TP=22 P=0.286 R=0.500 F1=0.364
  traffic_light: A=51 B=58 TP=38 P=0.655 R=0.745 F1=0.697
  traffic_sign: A=184 B=176 TP=105 P=0.597 R=0.571 F1=0.583
Attribute Cohen's kappa:
  color: 0.393
  facing: 1.000
  group: 0.402
  kind: undefined
  position: 1.000
  style: 0.000
  type: undefined
Mean polyline deviation: 0.91 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 8
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
