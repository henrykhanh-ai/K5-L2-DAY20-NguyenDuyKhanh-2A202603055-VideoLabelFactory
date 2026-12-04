# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export/team_clip05_N4_An.xml`
- Annotator B: `cvat_export/team_clip05_N4_Loan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=346 B=361 matched=249
Precision=0.690 Recall=0.720 F1=0.704
Per-class:
  drivable: A=50 B=50 TP=50 P=1.000 R=1.000 F1=1.000
  lane: A=41 B=77 TP=38 P=0.494 R=0.927 F1=0.644
  traffic_light: A=63 B=58 TP=23 P=0.397 R=0.365 F1=0.380
  traffic_sign: A=192 B=176 TP=138 P=0.784 R=0.719 F1=0.750
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.976
  facing: 0.705
  group: 0.955
  kind: undefined
  position: 1.000
  style: 1.000
  type: undefined
Mean polyline deviation: 2.37 px
ID mapping disagreements (proxy): 4
Attribute transitions (unverified flicker proxy): 6
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
