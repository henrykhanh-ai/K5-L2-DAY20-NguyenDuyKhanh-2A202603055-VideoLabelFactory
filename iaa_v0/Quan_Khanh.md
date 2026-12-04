# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_Quan.xml`
- Annotator B: `cvat_export/team_clip05_N4_Khanh.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=423 B=433 matched=127
Precision=0.293 Recall=0.300 F1=0.297
Per-class:
  drivable: A=100 B=91 TP=0 P=0.000 R=0.000 F1=0.000
  lane: A=70 B=74 TP=11 P=0.149 R=0.157 F1=0.153
  traffic_light: A=51 B=51 TP=45 P=0.882 R=0.882 F1=0.882
  traffic_sign: A=202 B=217 TP=71 P=0.327 R=0.351 F1=0.339
Attribute Cohen's kappa:
  color: 0.326
  facing: 1.000
  group: 0.125
  kind: undefined
  position: 0.000
  style: undefined
  type: undefined
Mean polyline deviation: 3.35 px
ID mapping disagreements (proxy): 1
Attribute transitions (unverified flicker proxy): 9
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
