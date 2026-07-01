"use client";
import { useEffect, useState } from "react";

const CHARS = "!<>-_\\\\/[]{}—=+*^?#________";

export const TextScramble = ({ text, duration = 800, delay = 0 }: { text: string, duration?: number, delay?: number }) => {
  const [displayText, setDisplayText] = useState("");
  
  useEffect(() => {
    let timeoutId: NodeJS.Timeout;
    
    const startAnimation = () => {
      let frame = 0;
      const steps = text.length;
      const frameDuration = duration / (steps || 1);
      
      const animate = () => {
        let result = "";
        for (let i = 0; i < steps; i++) {
          if (i < frame) {
            result += text[i];
          } else {
            result += CHARS[Math.floor(Math.random() * CHARS.length)];
          }
        }
        
        setDisplayText(result);
        
        if (frame < steps) {
          frame++;
          setTimeout(animate, frameDuration);
        }
      };
      
      animate();
    };
    
    if (delay > 0) {
      timeoutId = setTimeout(startAnimation, delay);
    } else {
      startAnimation();
    }
    
    return () => clearTimeout(timeoutId);
  }, [text, duration, delay]);
  
  return <span>{displayText || " ".repeat(text.length)}</span>;
};
