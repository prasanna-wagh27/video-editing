import React from 'react';
import {registerRoot, Composition, AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {Mark} from '../../shared/kit.jsx';
import {C, Cam, Sky, Lights, Fog, Ground, Road, Pile, Rocks, Truck, Crusher, Cabin, Lamp, Hills, Board, lerp, ease} from '../../shared/world3d.jsx';

const W = 1080, H = 1920;
const World = ({f}) => {
  const t = f / 30;
  const k = ease(t / 4);
  return <>
    <Cam pos={[lerp(40, 30, k), lerp(16, 11, k), lerp(52, 44, k)]} look={[lerp(-2, 0, k), 6, lerp(0, 2, k)]} fov={40} />
    <Sky kind="dusk" /><Fog kind="dusk" /><Lights kind="dusk" />
    <Ground /><Hills />
    <Road x={10} z0={-200} z1={80} />
    <Crusher p={[-8, 0, -6]} belt={t * 0.15} />
    <Pile p={[-8, 0, 20]} r={7} h={6} seed={2} />
    <Pile p={[-30, 0, -2]} r={6} h={5} seed={5} c="#a49a8c" />
    <Rocks n={50} area={[50, 50]} center={[-10, 4]} />
    <Cabin p={[3, 0, 14]} ry={0} boom={ease((t - 1) / 0.8)} />
    <Truck p={[11.5, 0, lerp(-10, 22, t / 4)]} wheelSpin={t * 4} lights />
    <Truck p={[8.5, 0, lerp(40, 8, t / 4)]} ry={Math.PI} body={C.yellow} load={0} wheelSpin={-t * 4} lights />
    <Truck p={[11.5, 0, lerp(-40, -12, t / 4)]} body="#2c7be5" wheelSpin={t * 4} lights />
    <Lamp p={[6, 0, 10]} /><Lamp p={[6, 0, -14]} /><Lamp p={[15, 0, 30]} />
    <Board p={[-2, 9.5, 16]} r={[0, 0.65, 0]} w={7} post={4.5} rows={[
      {t: 'आजचे डिस्पॅच', size: 54, color: '#9aa3b2', weight: 600},
      {t: '४० गाड्या', size: 150, color: '#fff', weight: 700, lh: 1.25},
      {t: '● प्लांट सुरू', size: 52, color: '#2fbf5b', weight: 600},
    ]} />
  </>;
};

const Label = ({children, style}) => <div style={{position: 'absolute', top: 92, padding: '10px 18px 6px', borderRadius: 10, background: 'rgba(10,12,18,0.62)', color: '#fff',
  fontFamily: 'ui-monospace, Menlo, monospace', fontSize: 26, letterSpacing: '0.06em', ...style}}>{children}</div>;

const Test = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#000', fontFamily: 'Anek Devanagari'}}>
    <ThreeCanvas width={W} height={H} shadows gl={{antialias: true, preserveDrawingBuffer: true}} dpr={1}>
      <World f={f} />
    </ThreeCanvas>
    <Label style={{left: 48, display: 'flex', alignItems: 'center', gap: 10}}><Mark size={26} color="#fff" /> OUTGRID LABS · <span style={{color: '#FFC52E'}}>CRUSHERDESK</span></Label>
    <Label style={{right: 48}}>WA <span style={{color: '#7CF29A'}}>80109 50380</span></Label>
    <div style={{position: 'absolute', left: 60, top: 1180, fontSize: 150, fontWeight: 700, color: '#fff', lineHeight: 1, textShadow: '0 6px 30px rgba(0,0,0,0.55)', letterSpacing: '-0.01em'}}>४० गाड्या</div>
    <div style={{position: 'absolute', left: 64, top: 1340, fontSize: 52, fontWeight: 500, color: '#ffffffcc', textShadow: '0 4px 20px rgba(0,0,0,0.6)'}}>दररोज बाहेर</div>
  </AbsoluteFill>;
};

registerRoot(() => <Composition id="Reel" component={Test} width={W} height={H} fps={30} durationInFrames={120} />);
