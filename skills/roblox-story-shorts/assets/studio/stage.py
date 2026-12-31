"""Small 3D stage for portrait films. World units are arbitrary, Y is up."""
import math
import os
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable

import moderngl as gl
import numpy as np
from PIL import Image


@dataclass
class Camera:
    eye: tuple = (0, 3, 11)
    aim: tuple = (0, 2.7, 0)
    fov: float = 55            # vertical degrees
    roll: float = 0           # radians
    set: Callable | None = None  # parameterless, static scenery cached by function
    sun: tuple = (.47, .83, .55)
    sky: tuple = (.13, .62, 1)
    shadows: float = 46       # width of shadow map in world units


_stack = [np.eye(4)]
_draws = {}


def clear():
    _draws.clear()
    _stack[:] = [np.eye(4)]


@contextmanager
def group(pos=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Nested transforms, applied as scale, X/Y/Z rotations in radians, translation."""
    x, y, z = rot
    a, b, c = math.cos(x), math.cos(y), math.cos(z)
    i, j, k = math.sin(x), math.sin(y), math.sin(z)
    frame = np.eye(4)
    frame[:3, :3] = np.array([
        [b*c, i*j*c-a*k, a*j*c+i*k],
        [b*k, i*j*k+a*c, a*j*k-i*c],
        [-j, i*b, a*b],
    ]) * scale
    frame[:3, 3] = pos
    _stack.append(_stack[-1] @ frame)
    try:
        yield
    finally:
        _stack.pop()


def world(pos=(0, 0, 0)):
    return tuple((_stack[-1] @ (*pos, 1))[:3])


@lru_cache(None)
def _rgb(code):
    return tuple(x / 255 for x in bytes.fromhex(code.removeprefix("#")))


def _primitive(name):
    def place(pos, size, color):
        frame = _stack[-1][:3].copy()
        frame[:, 3] += frame[:, :3] @ pos
        frame[:, :3] *= size
        rgb = _rgb(color) if isinstance(color, str) else tuple(color)
        _draws.setdefault(name, []).append((*frame.flat, *rgb))
    return place


box, soft, oval, cylinder = map(_primitive, ('box', 'soft', 'oval', 'cylinder'))


def _unit(v):
    return np.asarray(v) / max(1e-9, np.linalg.norm(v))


def _mesh(kind):
    rows = []

    def face(p, q, r, s):
        for xyz, normal in (p, q, r, p, r, s):
            rows.append((*xyz, *normal))

    if kind in ('box', 'soft'):
        edge = .39
        grid = (-.5, -edge, edge, .5) if kind == 'soft' else (-.5, .5)
        for axis in range(3):
            for sign in (-1, 1):
                def point(u, v):
                    p = np.roll((sign*.5, u, v), axis)
                    if kind == 'box':
                        return p, np.roll((sign, 0, 0), axis)
                    core = np.clip(p, -edge, edge)
                    n = _unit(p - core)
                    return core + (.5-edge)*n, n
                for u, u1 in zip(grid, grid[1:]):
                    for v, v1 in zip(grid, grid[1:]):
                        face(point(u, v), point(u1, v), point(u1, v1), point(u, v1))
    else:
        def point(theta, h):
            if kind == 'oval':
                n = np.array([math.cos(theta)*math.cos(h), math.sin(h), math.sin(theta)*math.cos(h)])
                return .5*n, n
            n = np.array([math.cos(theta), 0, math.sin(theta)])
            return .5*n + (0, h, 0), n
        count = 20
        for t in range(count):
            a, b = math.tau*t/count, math.tau*(t+1)/count
            if kind == 'cylinder':
                face(point(a, -.5), point(a, .5), point(b, .5), point(b, -.5))
                for d in (-1, 1):
                    for pos in ((0, d*.5, 0), point(a, d*.5)[0], point(b, d*.5)[0]):
                        rows.append((*pos, 0, d, 0))
            else:
                for i in range(-5, 5):
                    p, q = i*math.pi/10, (i+1)*math.pi/10
                    face(point(a, p), point(b, p), point(b, q), point(a, q))
    return np.asarray(rows, 'f')


def _view(eye, focus, roll=0):
    back = _unit(np.subtract(eye, focus))
    right = _unit(np.cross((0, 1, 0) if abs(back[1]) < .9999 else (0, 0, 1), back))
    up = np.cross(back, right)
    c, s = math.cos(roll), math.sin(roll)
    v = np.eye(4)
    v[:3, :3] = (right*c + up*s, up*c - right*s, back)
    v[:3, 3] = -v[:3, :3] @ eye
    return v


_VERTEX = """#version 330
uniform mat4 vp;
in vec3 vertex, normal, tint;
in vec4 mx, my, mz;
out vec3 surface, rgb, normal3;
void main() {
    vec4 p = vec4(vertex, 1.);
    surface = vec3(dot(mx,p), dot(my,p), dot(mz,p));
    normal3 = normalize(inverse(mat3(mx.xyz,my.xyz,mz.xyz))*normal);
    rgb = tint;
    gl_Position = vp*vec4(surface,1.);
}"""

_FRAGMENT = """#version 330
uniform mat4 light_vp;
uniform vec3 sun, camera;
uniform sampler2DShadow depth_map;
in vec3 surface, rgb, normal3;
out vec4 pixel;
void main() {
    vec3 n = normalize(normal3);
    vec3 v = normalize(camera-surface);
    float d = max(0., dot(n,sun));
    vec3 q = (light_vp*vec4(surface+n*.021,1.)).xyz*.5+.5;
    float shade = 1.;
    if (d>0. && max(abs(q.x-.5),abs(q.y-.5))<.498) {
        float sum = 0.;
        vec2 texel = 1./vec2(textureSize(depth_map,0));
        for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++)
            sum += texture(depth_map,vec3(q.xy+vec2(i,j)*texel*1.25,q.z-.00025));
        shade = mix(sum/9.,1.,smoothstep(.43,.498,max(abs(q.x-.5),abs(q.y-.5))));
    }
    vec3 light = vec3(.75,.79,.90)+n.y*.08+shade*d*vec3(.44,.405,.32);
    float gloss = .17*pow(max(dot(n,normalize(sun+v)),0.),48.)*shade;
    float edge = .135*pow(1.-clamp(dot(n,v),0.,1.),3.)*smoothstep(-.2,.85,n.y);
    vec3 c = rgb*light + gloss + edge;
    float haze = smoothstep(14.,155.,distance(camera,surface));
    pixel = vec4(mix(c,vec3(.78,.92,1.),haze),1.);
}"""

_SKY = """#version 330
out float height;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2);
    height=p.y;
    gl_Position=vec4(p*2.-1.,0.,1.);
}"""


def _matrix(program, name, value):
    program[name].write(np.asarray(value.T, 'f').tobytes())


class Stage:
    """Offline OpenGL renderer. Keep one instance per output size."""
    def __init__(self, width, height, samples=4):
        backend = os.getenv('SHORTS_GL')
        options = dict(backend=backend) if backend else {}
        try:
            self.ctx = ctx = gl.create_standalone_context(require=330, **options)
        except Exception as error:
            raise RuntimeError("OpenGL 3.3 is required. On headless Linux try SHORTS_GL=egl with Mesa.") from error
        self.program = ctx.program(vertex_shader=_VERTEX, fragment_shader=_FRAGMENT)
        self.depth = ctx.program(vertex_shader=_VERTEX, fragment_shader='#version 330\nvoid main(){}')
        self.sky = ctx.program(vertex_shader=_SKY, fragment_shader="""#version 330
            uniform vec3 sky; in float height; out vec4 pixel;
            void main(){pixel=vec4(mix(vec3(.96,.99,1.),sky,smoothstep(.18,1.17,height)),1.);}""")
        self.sky_vao = ctx.vertex_array(self.sky, [])
        self.cache = {}
        self.buffers = {k: ctx.buffer(_mesh(k).tobytes()) for k in ('box', 'soft', 'oval', 'cylinder')}
        self.size = width, height
        self.target = ctx.simple_framebuffer(self.size)
        n = min(samples, ctx.max_samples)
        self.work = ctx.simple_framebuffer(self.size, samples=n) if n > 1 else self.target
        self.shadow = ctx.depth_texture((2048, 2048))
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.light_pass = ctx.framebuffer(depth_attachment=self.shadow)

    def _upload(self, draws):
        batch = []
        for name, items in draws.items():
            b = self.ctx.buffer(np.asarray(items, 'f').tobytes())
            vertices = self.buffers[name]
            image = self.ctx.vertex_array(self.program, [
                (vertices, '3f 3f', 'vertex', 'normal'),
                (b, '4f 4f 4f 3f /i', 'mx', 'my', 'mz', 'tint')])
            depth = self.ctx.vertex_array(self.depth, [
                (vertices, '3f 12x', 'vertex'),
                (b, '4f 4f 4f 12x /i', 'mx', 'my', 'mz')])
            batch.append((len(items), image, depth, b))
        return batch

    def render(self, shot, seconds):
        clear()
        cam = shot(seconds)
        if not isinstance(cam, Camera):
            raise TypeError('shot(t) must return a Camera')
        dynamic = self._upload(_draws)
        if cam.set is not None and cam.set not in self.cache:
            clear()
            cam.set()
            self.cache[cam.set] = self._upload(_draws)
        objects = self.cache.get(cam.set, []) + dynamic
        sun = _unit(cam.sun)
        view = _view(np.asarray(cam.aim)+sun*128, cam.aim)
        light = np.diag([2/cam.shadows, 2/cam.shadows, -1/128, 1]) @ view
        light[2, 3] -= 1
        self.ctx.enable(gl.DEPTH_TEST)
        self.light_pass.use()
        self.light_pass.clear()
        _matrix(self.depth, 'vp', light)
        for count, _, vao, _ in objects:
            vao.render(instances=count)

        self.work.use()
        self.work.clear()
        self.ctx.disable(gl.DEPTH_TEST)
        self.sky['sky'] = cam.sky
        self.sky_vao.render(vertices=3)
        self.ctx.enable(gl.DEPTH_TEST)
        self.shadow.use(0)
        self.program['depth_map'] = 0
        self.program['camera'] = cam.eye
        self.program['sun'] = tuple(sun)
        w, h = self.size
        f = 1/math.tan(math.radians(cam.fov)/2)
        proj = np.array([[f*h/w, 0, 0, 0], [0, f, 0, 0],
                         [0, 0, -1.0004, -.160032], [0, 0, -1, 0]])
        _matrix(self.program, 'vp', proj @ _view(cam.eye, cam.aim, cam.roll))
        _matrix(self.program, 'light_vp', light)
        for count, vao, _, _ in objects:
            vao.render(instances=count)
        if self.work != self.target:
            self.ctx.copy_framebuffer(self.target, self.work)
        for _, vao, shadow, buffer in dynamic:
            vao.release()
            shadow.release()
            buffer.release()
        return Image.frombytes("RGB", self.size, self.target.read(components=3), "raw", "RGB", 0, -1)
