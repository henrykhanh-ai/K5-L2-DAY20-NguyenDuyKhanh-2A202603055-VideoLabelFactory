# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Quan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=379 B=619 matched=287
Precision=0.464 Recall=0.757 F1=0.575
Per-class:
  drivable: A=100 B=231 TP=8 P=0.035 R=0.080 F1=0.048
  lane: A=44 B=109 TP=44 P=0.404 R=1.000 F1=0.575
  traffic_light: A=51 B=51 TP=51 P=1.000 R=1.000 F1=1.000
  traffic_sign: A=184 B=228 TP=184 P=0.807 R=1.000 F1=0.893
Attribute Cohen's kappa:
  area_type: undefined
  color: 1.000
  facing: 1.000
  group: 1.000
  kind: undefined
  position: 0.638
  style: undefined
  type: undefined
Mean polyline deviation: 0.00 px
ID mapping disagreements (proxy): 3
Attribute transitions (unverified flicker proxy): 21
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
