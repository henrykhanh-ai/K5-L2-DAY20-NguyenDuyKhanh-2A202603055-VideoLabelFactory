# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_Quan.xml`
- Annotator B: `cvat_export/team_clip05_N4_Khanh.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=619 B=433 matched=184
Precision=0.425 Recall=0.297 F1=0.350
Per-class:
  drivable: A=231 B=91 TP=52 P=0.571 R=0.225 F1=0.323
  lane: A=109 B=74 TP=16 P=0.216 R=0.147 F1=0.175
  traffic_light: A=51 B=51 TP=45 P=0.882 R=0.882 F1=0.882
  traffic_sign: A=228 B=217 TP=71 P=0.327 R=0.311 F1=0.319
Attribute Cohen's kappa:
  area_type: 0.000
  color: 0.392
  facing: 1.000
  group: 0.125
  kind: undefined
  position: 0.230
  style: undefined
  type: undefined
Mean polyline deviation: 3.14 px
ID mapping disagreements (proxy): 3
Attribute transitions (unverified flicker proxy): 17
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
