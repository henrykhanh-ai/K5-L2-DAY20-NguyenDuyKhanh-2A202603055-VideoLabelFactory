# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Khanh.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=346 B=433 matched=174
Precision=0.402 Recall=0.503 F1=0.447
Per-class:
  drivable: A=50 B=91 TP=50 P=0.549 R=1.000 F1=0.709
  lane: A=41 B=74 TP=14 P=0.189 R=0.341 F1=0.243
  traffic_light: A=63 B=51 TP=15 P=0.294 R=0.238 F1=0.263
  traffic_sign: A=192 B=217 TP=95 P=0.438 R=0.495 F1=0.465
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.610
  facing: 0.498
  group: -0.002
  kind: undefined
  position: 1.000
  style: 0.000
  type: undefined
Mean polyline deviation: 2.77 px
ID mapping disagreements (proxy): 1
Attribute transitions (unverified flicker proxy): 2
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
