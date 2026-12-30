import {Composition} from 'remotion';
import {Short} from './Short';
import plan from './plan.json';
export const Root = () => (
  <Composition id="short" component={Short} width={1080} height={1920} fps={30} durationInFrames={Math.floor(plan.T * 30)} />
);
