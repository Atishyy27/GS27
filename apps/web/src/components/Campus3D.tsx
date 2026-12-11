"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  BufferAttribute,
  BufferGeometry,
  Color,
  DirectionalLight,
  Fog,
  HemisphereLight,
  Mesh,
  MeshLambertMaterial,
  PerspectiveCamera,
  PlaneGeometry,
  Scene,
  WebGLRenderer,
} from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { buildSgsits } from "@/lib/campus3d/sgsits.js";

// SGSITS main building and campus, the same model as indoripohe (src/hero/sgsits.js).
export default function Campus3D() {
  const box = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    let renderer: WebGLRenderer;
    try {
      renderer = new WebGLRenderer({ antialias: true });
    } catch {
      setFailed(true);
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(el.clientWidth, el.clientHeight);
    el.appendChild(renderer.domElement);

    const scene = new Scene();
    scene.background = new Color(0xb8c8d6);
    scene.fog = new Fog(0xb8c8d6, 350, 900);
    scene.add(new HemisphereLight(0xffffff, 0x9a9080, 1.3));
    const sun = new DirectionalLight(0xffffff, 1.9);
    sun.position.set(40, 60, 50);
    scene.add(sun);

    const ground = new Mesh(new PlaneGeometry(1600, 1600), new MeshLambertMaterial({ color: 0xb9ad95 }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.02;
    scene.add(ground);

    const m = buildSgsits();
    const geo = new BufferGeometry();
    geo.setAttribute("position", new BufferAttribute(m.position, 3));
    geo.setAttribute("normal", new BufferAttribute(m.normal, 3));
    geo.setAttribute("color", new BufferAttribute(m.color, 3, true));
    const mat = new MeshLambertMaterial({ vertexColors: true });
    scene.add(new Mesh(geo, mat));

    const camera = new PerspectiveCamera(40, el.clientWidth / el.clientHeight, 1, 2400);
    camera.position.set(5 + Math.sin(0.5) * 70, 14, Math.cos(0.5) * 70);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(5, 5, 0);
    controls.enableDamping = true;
    controls.minDistance = 20;
    controls.maxDistance = 520;
    controls.maxPolarAngle = Math.PI / 2 - 0.05;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.4;
    const stop = () => (controls.autoRotate = false);
    renderer.domElement.addEventListener("pointerdown", stop);
    renderer.domElement.addEventListener("wheel", stop, { passive: true });

    let raf = 0;
    const frame = () => {
      controls.update();
      renderer.render(scene, camera);
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);

    const resize = () => {
      camera.aspect = el.clientWidth / el.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(el.clientWidth, el.clientHeight);
    };
    window.addEventListener("resize", resize);

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", resize);
      renderer.domElement.removeEventListener("pointerdown", stop);
      renderer.domElement.removeEventListener("wheel", stop);
      controls.dispose();
      geo.dispose();
      mat.dispose();
      ground.geometry.dispose();
      (ground.material as MeshLambertMaterial).dispose();
      renderer.dispose();
      renderer.domElement.remove();
    };
  }, []);

  return (
    <div className="relative h-[100svh] w-full overflow-hidden">
      <div ref={box} style={{ position: "absolute", inset: 0 }} />
      <div className="pointer-events-none absolute inset-y-0 left-0 w-full bg-gradient-to-r from-black/60 via-black/20 to-transparent sm:w-[560px]" />

      <div className="pointer-events-none absolute left-4 right-4 top-20 max-w-md sm:left-8 sm:right-auto sm:top-24">
        <p className="text-xs font-bold tracking-[0.2em] text-[#ff5a36]">SGSITS INDORE</p>
        <h1 className="mt-2 text-5xl font-extrabold leading-none text-white sm:text-7xl">GS27</h1>
        <p className="mt-3 text-sm text-white/80 sm:text-base">
          Started by the 2027 batch, for every batch after. Drag to look around the campus.
        </p>
        {failed && <p className="mt-3 text-sm text-white/80">This browser cannot draw 3D. Use the campus map instead.</p>}
      </div>

      <div className="absolute bottom-4 left-4 flex gap-3 sm:bottom-8 sm:left-8">
        <Link href="/library" className="rounded-xl bg-[#ff5a36] px-4 py-2.5 text-sm font-bold text-white">
          Open the library
        </Link>
        <Link href="/map" className="rounded-xl border border-white/20 bg-black/50 px-4 py-2.5 text-sm font-bold text-white">
          Campus map
        </Link>
      </div>
    </div>
  );
}
