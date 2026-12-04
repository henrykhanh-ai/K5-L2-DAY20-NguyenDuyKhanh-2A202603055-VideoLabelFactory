# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Khanh.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=379 B=433 matched=129
Precision=0.298 Recall=0.340 F1=0.318
Per-class:
  drivable: A=100 B=91 TP=0 P=0.000 R=0.000 F1=0.000
  lane: A=44 B=74 TP=13 P=0.176 R=0.295 F1=0.220
  traffic_light: A=51 B=51 TP=45 P=0.882 R=0.882 F1=0.882
  traffic_sign: A=184 B=217 TP=71 P=0.327 R=0.386 F1=0.354
Attribute Cohen's kappa:
  color: 0.356
  facing: 1.000
  group: 0.125
  kind: undefined
  position: 0.610
  style: undefined
  type: undefined
Mean polyline deviation: 3.26 px
ID mapping disagreements (proxy): 1
Attribute transitions (unverified flicker proxy): 4
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
