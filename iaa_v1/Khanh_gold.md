# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export\team_clip05_N4_R2_Khanh.xml`
- Annotator B: `cvat_export\team_clip05_N4_gold.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=359 B=378 matched=291
Precision=0.770 Recall=0.811 F1=0.790
Per-class:
  drivable: A=90 B=50 TP=50 P=1.000 R=0.556 F1=0.714
  lane: A=41 B=59 TP=13 P=0.220 R=0.317 F1=0.260
  traffic_light: A=60 B=69 TP=60 P=0.870 R=1.000 F1=0.930
  traffic_sign: A=168 B=200 TP=168 P=0.840 R=1.000 F1=0.913
Attribute Cohen's kappa:
  area_type: undefined
  color: 1.000
  facing: 0.771
  group: 0.454
  kind: undefined
  position: 1.000
  style: 1.000
  type: undefined
Mean polyline deviation: 2.06 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 8
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
