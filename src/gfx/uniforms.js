import * as T from 'three';
const c = () => ({ value: new T.Color(0, 0, 0) }), v = (x = 0, y = 0, z = 0) => ({ value: new T.Vector3(x, y, z) }), v4 = (...a) => ({ value: new T.Vector4(...a) });
/** One set of uniforms shared by every material in the world. */
export const G = {
  uTime: { value: 0 }, uCam: v(), uSunDir: v(0, 1, 0), uSunCol: c(), uAmbUp: c(), uAmbHor: c(), uAmbDn: c(), uSkyTex: { value: null }, uAir: v4(3e-5, 1 / 900, 0, 0), uAir2: v4(0.05, 0, 0, 560), uMistCol: c(), uWind: v(2, 0, 1), uFlash: { value: 0 }, uHush: v4(0, 0, 0, 0),
  uSh0: { value: null }, uSh1: { value: null }, uShM0: { value: new T.Matrix4() }, uShM1: { value: new T.Matrix4() }, uShP: v4(1 / 1024, 1 / 1024, 0, 0), uTerrSh: { value: null }, uCloudMap: { value: null }, uCloud: v4(0.45, 860, 1420, 1 / 9000), uCloudOff: v4(),
  uPL: { value: [0, 1, 2, 3].map(() => new T.Vector4(0, 0, 0, 0)) }, uPLc: { value: [0, 1, 2, 3].map(() => new T.Color(0, 0, 0)) }, uHark: v4(0, 0, 0, 0),
};
