import React from "react";
import { Composition } from "remotion";
import { Short, totalFrames, FPS } from "./Short";
import sample from "./sample-props.json";

export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short as any}
    fps={FPS}
    width={1080}
    height={1920}
    durationInFrames={300}
    defaultProps={sample as any}
    calculateMetadata={({ props }) => ({ durationInFrames: totalFrames(props as any) })}
  />
);
