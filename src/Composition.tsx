import {
  AbsoluteFill,
  Composition,
  interpolate,
  Series,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const SCENE = 120; // 4s per scene at 30fps
const scenes = [Title, Counter, Bars, List, Outro];

export const MyComposition = () => {
  return (
    <Composition
      id="MyComp"
      component={MyComponent}
      durationInFrames={SCENE * scenes.length}
      fps={30}
      width={1280}
      height={720}
    />
  );
};

export const MyComponent: React.FC = () => {
  return (
    <Series>
      {scenes.map((S, i) => (
        <Series.Sequence key={i} durationInFrames={SCENE}>
          <Frame hue={220 + i * 30}>
            <S />
          </Frame>
        </Series.Sequence>
      ))}
    </Series>
  );
};

// Shared background plus fade in/out, so every scene cuts smoothly.
const Frame: React.FC<{ hue: number; children: React.ReactNode }> = ({
  hue,
  children,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 15, SCENE - 15, SCENE], [0, 1, 1, 0]);
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, hsl(${hue}, 70%, 25%), hsl(${hue + 60}, 70%, 12%))`,
        justifyContent: "center",
        alignItems: "center",
        color: "white",
        fontFamily: "sans-serif",
        fontWeight: 800,
      }}
    >
      <AbsoluteFill
        style={{ justifyContent: "center", alignItems: "center", opacity }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const useSpring = (delay = 0) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps });
};

const Pop: React.FC<{ delay: number; children: React.ReactNode }> = ({
  delay,
  children,
}) => {
  const s = useSpring(delay);
  return (
    <span
      style={{
        display: "inline-block",
        opacity: s,
        transform: `translateY(${(1 - s) * 80}px) scale(${0.6 + 0.4 * s})`,
      }}
    >
      {children}
    </span>
  );
};

function Title() {
  return (
    <div style={{ fontSize: 110, display: "flex", gap: 32 }}>
      {["Made", "with", "Remotion"].map((w, i) => (
        <Pop key={w} delay={i * 10}>
          {w}
        </Pop>
      ))}
    </div>
  );
}

function Counter() {
  const frame = useCurrentFrame();
  const n = Math.round(
    interpolate(frame, [10, 80], [0, 1000], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }),
  );
  return (
    <div style={{ textAlign: "center" }}>
      <div style={{ fontSize: 200 }}>{n}</div>
      <Pop delay={70}>
        <div style={{ fontSize: 50, fontWeight: 400 }}>
          frames of pure React
        </div>
      </Pop>
    </div>
  );
}

function Bars() {
  const values = [40, 70, 55, 90, 100];
  return (
    <div style={{ textAlign: "center" }}>
      <div
        style={{
          display: "flex",
          gap: 30,
          alignItems: "flex-end",
          height: 360,
        }}
      >
        {values.map((v, i) => (
          <BarItem key={i} value={v} delay={i * 6} />
        ))}
      </div>
      <div style={{ fontSize: 50, marginTop: 30 }}>Animate your data</div>
    </div>
  );
}

const BarItem: React.FC<{ value: number; delay: number }> = ({
  value,
  delay,
}) => {
  const s = useSpring(delay);
  return (
    <div
      style={{
        width: 90,
        height: value * 3.6 * s,
        background: "white",
        borderRadius: 12,
      }}
    />
  );
};

function List() {
  return (
    <div
      style={{
        fontSize: 64,
        display: "flex",
        flexDirection: "column",
        gap: 24,
      }}
    >
      {["✓ Write components", "✓ Preview in the studio", "✓ Render to MP4"].map(
        (t, i) => (
          <Pop key={t} delay={10 + i * 15}>
            {t}
          </Pop>
        ),
      )}
    </div>
  );
}

function Outro() {
  const s = useSpring(5);
  return (
    <div style={{ fontSize: 110, transform: `scale(${s})`, opacity: s }}>
      Thanks for watching
    </div>
  );
}
