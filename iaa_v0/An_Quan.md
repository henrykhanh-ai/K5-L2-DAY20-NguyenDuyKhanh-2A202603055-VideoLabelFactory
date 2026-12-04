# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Quan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=346 B=423 matched=118
Precision=0.279 Recall=0.341 F1=0.307
Per-class:
  drivable: A=50 B=100 TP=0 P=0.000 R=0.000 F1=0.000
  lane: A=41 B=70 TP=8 P=0.114 R=0.195 F1=0.144
  traffic_light: A=63 B=51 TP=11 P=0.216 R=0.175 F1=0.193
  traffic_sign: A=192 B=202 TP=99 P=0.490 R=0.516 F1=0.503
Attribute Cohen's kappa:
  color: 0.367
  facing: 0.498
  group: 0.365
  kind: undefined
  position: 0.000
  style: undefined
  type: undefined
Mean polyline deviation: 2.18 px
ID mapping disagreements (proxy): 2
Attribute transitions (unverified flicker proxy): 11
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
