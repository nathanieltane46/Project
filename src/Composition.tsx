import {
  AbsoluteFill,
  Composition,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export const MyComposition = () => {
  return (
    <Composition
      id="MyComp"
      component={MyComponent}
      durationInFrames={150}
      fps={30}
      width={1280}
      height={720}
    />
  );
};

const words = ["Made", "with", "Remotion"];

export const MyComponent: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 20, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp" },
  );
  const hue = interpolate(frame, [0, durationInFrames], [220, 300]);

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, hsl(${hue}, 70%, 25%), hsl(${hue + 60}, 70%, 12%))`,
        justifyContent: "center",
        alignItems: "center",
        gap: 32,
        flexDirection: "row",
        opacity: fadeOut,
        fontFamily: "sans-serif",
      }}
    >
      {words.map((word, i) => {
        const s = spring({ frame: frame - i * 10, fps });
        return (
          <span
            key={word}
            style={{
              color: "white",
              fontSize: 110,
              fontWeight: 800,
              opacity: s,
              transform: `translateY(${(1 - s) * 80}px) scale(${0.6 + 0.4 * s})`,
            }}
          >
            {word}
          </span>
        );
      })}
    </AbsoluteFill>
  );
};
