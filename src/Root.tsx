import React from "react";
import { Composition } from "remotion";
import { VideoComposition, VideoProps, calcTotalFrames } from "./VideoComposition";

const defaultProps: VideoProps = {
  width: 1080,
  height: 1920,
  fps: 30,
  scenes: [
    {
      type: "title",
      durationSec: 3,
      headline: "Video Editor AI",
      subheadline: "Footage + Product Animation Engine",
      bgColor: "#0F172A",
      textColor: "#F8FAFC",
      accentColor: "#38BDF8",
      transition: { type: "fade", durationSec: 0.5 },
    },
    {
      type: "product",
      durationSec: 4,
      title: "Ready for Production",
      subtitle: "Smooth transitions & spring motion",
      badge: "NEW",
      bgColor: "#1E293B",
      accentColor: "#22C55E",
      animation: "spring-pop",
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MainVideo"
      component={VideoComposition}
      durationInFrames={calcTotalFrames(defaultProps)}
      fps={defaultProps.fps}
      width={defaultProps.width}
      height={defaultProps.height}
      defaultProps={defaultProps}
      calculateMetadata={({ props }) => {
        const p = { ...defaultProps, ...props };
        return {
          durationInFrames: calcTotalFrames(p),
          fps: p.fps || 30,
          width: p.width || 1080,
          height: p.height || 1920,
        };
      }}
    />
  );
};
