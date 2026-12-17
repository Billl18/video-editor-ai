import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { TransitionSeries, linearTiming, springTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { flip } from "@remotion/transitions/flip";
import { clockWipe } from "@remotion/transitions/clock-wipe";

export type TransitionSpec = {
  type?: "fade" | "slide" | "wipe" | "flip" | "clockWipe" | "none";
  direction?: "from-left" | "from-right" | "from-top" | "from-bottom";
  durationSec?: number;
};

export type OverlayTextSpec = {
  headline?: string;
  subheadline?: string;
  position?: "top" | "center" | "bottom";
  color?: string;
};

export type SceneSpec = {
  type: "footage" | "image" | "product" | "title";
  durationSec: number;
  src?: string;
  trimBeforeSec?: number;
  playbackRate?: number;
  fit?: "cover" | "contain";
  volume?: number;
  kenBurns?: "zoom-in" | "zoom-out" | "pan-left" | "pan-right" | "none";
  // Product / Title fields
  title?: string;
  subtitle?: string;
  headline?: string;
  subheadline?: string;
  badge?: string;
  imageSrc?: string;
  bgColor?: string;
  textColor?: string;
  accentColor?: string;
  animation?: "spring-pop" | "slide-up" | "float";
  overlayText?: OverlayTextSpec;
  transition?: TransitionSpec;
};

export type VideoProps = {
  width: number;
  height: number;
  fps: number;
  bgm?: { src: string; volume?: number };
  scenes: SceneSpec[];
};

export function calcTotalFrames(props: VideoProps): number {
  const fps = props.fps || 30;
  const scenes = props.scenes || [];
  let total = 0;
  for (let i = 0; i < scenes.length; i++) {
    total += Math.max(1, Math.round((scenes[i].durationSec || 3) * fps));
    if (i < scenes.length - 1 && scenes[i].transition && scenes[i].transition!.type !== "none") {
      const tFrames = Math.max(1, Math.round((scenes[i].transition!.durationSec || 0.5) * fps));
      total -= Math.min(tFrames, Math.floor((scenes[i].durationSec || 3) * fps * 0.4));
    }
  }
  return Math.max(fps, total);
}

const resolveMedia = (src?: string): string => {
  if (!src) return "";
  if (src.startsWith("http://") || src.startsWith("https://") || src.startsWith("data:")) {
    return src;
  }
  return staticFile(src.replace(/^\/+/, ""));
};

const OverlayCaption: React.FC<{ spec?: OverlayTextSpec }> = ({ spec }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!spec || (!spec.headline && !spec.subheadline)) return null;

  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const posStyle: React.CSSProperties =
    spec.position === "top"
      ? { top: 90, bottom: "auto" }
      : spec.position === "center"
      ? { top: "50%", transform: `translateY(calc(-50% + ${(1 - pop) * 24}px))` }
      : { bottom: 110, top: "auto" };

  return (
    <div
      style={{
        position: "absolute",
        left: 48,
        right: 48,
        textAlign: "center",
        opacity: pop,
        transform: spec.position === "center" ? undefined : `translateY(${(1 - pop) * 24}px)`,
        ...posStyle,
      }}
    >
      <div
        style={{
          display: "inline-block",
          background: "rgba(15, 23, 42, 0.72)",
          backdropFilter: "blur(8px)",
          padding: "18px 28px",
          borderRadius: 18,
          color: spec.color || "#FFFFFF",
          fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
        }}
      >
        {spec.headline && (
          <div style={{ fontSize: 52, fontWeight: 800, lineHeight: 1.15 }}>{spec.headline}</div>
        )}
        {spec.subheadline && (
          <div style={{ fontSize: 30, fontWeight: 500, opacity: 0.9, marginTop: 8 }}>{spec.subheadline}</div>
        )}
      </div>
    </div>
  );
};

const KenBurnsMedia: React.FC<{ scene: SceneSpec; isVideo: boolean }> = ({ scene, isVideo }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const progress = Math.min(1, frame / Math.max(1, durationInFrames - 1));

  let scale = 1;
  let tx = 0;
  if (scene.kenBurns === "zoom-in") scale = interpolate(progress, [0, 1], [1.0, 1.12]);
  else if (scene.kenBurns === "zoom-out") scale = interpolate(progress, [0, 1], [1.12, 1.0]);
  else if (scene.kenBurns === "pan-left") {
    scale = 1.08;
    tx = interpolate(progress, [0, 1], [24, -24]);
  } else if (scene.kenBurns === "pan-right") {
    scale = 1.08;
    tx = interpolate(progress, [0, 1], [-24, 24]);
  }

  const mediaSrc = resolveMedia(scene.src);
  const fit = scene.fit || "cover";
  const style: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: fit,
    transform: `scale(${scale}) translateX(${tx}px)`,
  };

  return (
    <AbsoluteFill style={{ backgroundColor: scene.bgColor || "#000000", overflow: "hidden" }}>
      {isVideo ? (
        <OffthreadVideo
          src={mediaSrc}
          startFrom={Math.round((scene.trimBeforeSec || 0) * fps)}
          playbackRate={scene.playbackRate || 1}
          volume={scene.volume !== undefined ? scene.volume : 1}
          style={style}
        />
      ) : (
        <Img src={mediaSrc} style={style} />
      )}
      <OverlayCaption spec={scene.overlayText} />
    </AbsoluteFill>
  );
};

const ProductScene: React.FC<{ scene: SceneSpec }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 12, stiffness: 110 } });
  const floatY = scene.animation === "float" ? Math.sin(frame / 12) * 10 : 0;
  const scale = scene.animation === "spring-pop" ? interpolate(enter, [0, 1], [0.82, 1]) : 1;
  const slideY = scene.animation === "slide-up" ? interpolate(enter, [0, 1], [60, 0]) : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: scene.bgColor || "#0F172A",
        justifyContent: "center",
        alignItems: "center",
        padding: 64,
        fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
      }}
    >
      <div
        style={{
          opacity: enter,
          transform: `translateY(${slideY + floatY}px) scale(${scale})`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          gap: 24,
          maxWidth: "88%",
        }}
      >
        {scene.badge && (
          <div
            style={{
              backgroundColor: scene.accentColor || "#38BDF8",
              color: "#0F172A",
              fontWeight: 800,
              fontSize: 26,
              padding: "8px 24px",
              borderRadius: 999,
              letterSpacing: 1.5,
            }}
          >
            {scene.badge}
          </div>
        )}
        {scene.imageSrc && (
          <Img
            src={resolveMedia(scene.imageSrc)}
            style={{
              maxWidth: "80%",
              maxHeight: 620,
              objectFit: "contain",
              borderRadius: 24,
              boxShadow: "0 24px 60px rgba(0,0,0,0.45)",
            }}
          />
        )}
        {scene.title && (
          <div style={{ fontSize: 64, fontWeight: 900, color: scene.textColor || "#F8FAFC", lineHeight: 1.12 }}>
            {scene.title}
          </div>
        )}
        {scene.subtitle && (
          <div style={{ fontSize: 34, fontWeight: 500, color: scene.textColor || "#CBD5E1", opacity: 0.9 }}>
            {scene.subtitle}
          </div>
        )}
      </div>
      <OverlayCaption spec={scene.overlayText} />
    </AbsoluteFill>
  );
};

const TitleScene: React.FC<{ scene: SceneSpec }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 100 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: scene.bgColor || "#0F172A",
        justifyContent: "center",
        alignItems: "center",
        padding: 72,
        fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
      }}
    >
      <div
        style={{
          opacity: enter,
          transform: `translateY(${(1 - enter) * 32}px)`,
          textAlign: "center",
        }}
      >
        <div
          style={{
            width: 90,
            height: 8,
            borderRadius: 4,
            backgroundColor: scene.accentColor || "#38BDF8",
            margin: "0 auto 28px auto",
          }}
        />
        <div style={{ fontSize: 72, fontWeight: 900, color: scene.textColor || "#F8FAFC", lineHeight: 1.12 }}>
          {scene.headline || scene.title || ""}
        </div>
        {(scene.subheadline || scene.subtitle) && (
          <div style={{ fontSize: 34, fontWeight: 500, color: scene.textColor || "#CBD5E1", marginTop: 18, opacity: 0.88 }}>
            {scene.subheadline || scene.subtitle}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

function renderTransition(spec: TransitionSpec | undefined, width: number, height: number, fps: number) {
  if (!spec || spec.type === "none") return null;
  const dur = Math.max(2, Math.round((spec.durationSec || 0.5) * fps));
  const timing = linearTiming({ durationInFrames: dur });
  const dir = spec.direction || "from-right";

  switch (spec.type) {
    case "slide":
      return <TransitionSeries.Transition presentation={slide({ direction: dir })} timing={timing} />;
    case "wipe":
      return <TransitionSeries.Transition presentation={wipe({ direction: dir })} timing={timing} />;
    case "flip":
      return <TransitionSeries.Transition presentation={flip({ direction: dir })} timing={springTiming({ config: { damping: 200 }, durationInFrames: dur })} />;
    case "clockWipe":
      return <TransitionSeries.Transition presentation={clockWipe({ width, height })} timing={timing} />;
    case "fade":
    default:
      return <TransitionSeries.Transition presentation={fade()} timing={timing} />;
  }
}

export const VideoComposition: React.FC<VideoProps> = (props) => {
  const { width, height, fps } = useVideoConfig();
  const scenes = props.scenes || [];

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {props.bgm?.src && (
        <Audio src={resolveMedia(props.bgm.src)} volume={props.bgm.volume !== undefined ? props.bgm.volume : 0.25} loop />
      )}
      <TransitionSeries>
        {scenes.map((sc, idx) => {
          const seqFrames = Math.max(1, Math.round((sc.durationSec || 3) * fps));
          const tr = idx < scenes.length - 1 ? renderTransition(sc.transition, width, height, fps) : null;
          return (
            <React.Fragment key={idx}>
              <TransitionSeries.Sequence durationInFrames={seqFrames}>
                {sc.type === "footage" && <KenBurnsMedia scene={sc} isVideo={true} />}
                {sc.type === "image" && <KenBurnsMedia scene={sc} isVideo={false} />}
                {sc.type === "product" && <ProductScene scene={sc} />}
                {sc.type === "title" && <TitleScene scene={sc} />}
              </TransitionSeries.Sequence>
              {tr}
            </React.Fragment>
          );
        })}
      </TransitionSeries>
    </AbsoluteFill>
  );
};
