<template>
  <transition
    :name="name"
    :mode="mode"
    @before-enter="beforeEnter"
    @enter="enter"
    @after-enter="afterEnter"
    @before-leave="beforeLeave"
    @leave="leave"
    @after-leave="afterLeave"
  >
    <slot />
  </transition>
</template>

<script setup lang="ts">
import { ref } from 'vue'

interface Props {
  name?: string
  mode?: 'in-out' | 'out-in' | 'default'
  duration?: number
  delay?: number
}

const props = withDefaults(defineProps<Props>(), {
  name: 'fade',
  mode: 'default',
  duration: 300,
  delay: 0,
})

const beforeEnter = (el: Element) => {
  el.style.transitionDuration = `${props.duration}ms`
  el.style.transitionDelay = `${props.delay}ms`
}

const enter = (el: Element, done: () => void) => {
  done()
}

const afterEnter = (el: Element) => {
  el.style.transitionDuration = ''
  el.style.transitionDelay = ''
}

const beforeLeave = (el: Element) => {
  el.style.transitionDuration = `${props.duration}ms`
  el.style.transitionDelay = `${props.delay}ms`
}

const leave = (el: Element, done: () => void) => {
  done()
}

const afterLeave = (el: Element) => {
  el.style.transitionDuration = ''
  el.style.transitionDelay = ''
}
</script>

<style scoped lang="scss">
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--transition-base);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all var(--transition-base);
}

.slide-up-enter-from {
  opacity: 0;
  transform: translateY(30px);
}

.slide-up-leave-to {
  opacity: 0;
  transform: translateY(-30px);
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all var(--transition-base);
}

.slide-down-enter-from {
  opacity: 0;
  transform: translateY(-30px);
}

.slide-down-leave-to {
  opacity: 0;
  transform: translateY(30px);
}

.slide-left-enter-active,
.slide-left-leave-active {
  transition: all var(--transition-base);
}

.slide-left-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.slide-left-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

.slide-right-enter-active,
.slide-right-leave-active {
  transition: all var(--transition-base);
}

.slide-right-enter-from {
  opacity: 0;
  transform: translateX(-30px);
}

.slide-right-leave-to {
  opacity: 0;
  transform: translateX(30px);
}

.scale-enter-active,
.scale-leave-active {
  transition: all var(--transition-base);
}

.scale-enter-from,
.scale-leave-to {
  opacity: 0;
  transform: scale(0.9);
}

.zoom-enter-active,
.zoom-leave-active {
  transition: all var(--transition-base);
}

.zoom-enter-from,
.zoom-leave-to {
  opacity: 0;
  transform: scale(0.5);
}

.bounce-enter-active {
  animation: bounce-in var(--transition-base);
}

.bounce-leave-active {
  animation: bounce-in var(--transition-base) reverse;
}

@keyframes bounce-in {
  0% {
    transform: scale(0);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

.flip-enter-active,
.flip-leave-active {
  transition: all var(--transition-base);
}

.flip-enter-from {
  opacity: 0;
  transform: perspective(400px) rotateY(-90deg);
}

.flip-leave-to {
  opacity: 0;
  transform: perspective(400px) rotateY(90deg);
}

.rotate-enter-active,
.rotate-leave-active {
  transition: all var(--transition-base);
}

.rotate-enter-from {
  opacity: 0;
  transform: rotate(-180deg);
}

.rotate-leave-to {
  opacity: 0;
  transform: rotate(180deg);
}
</style>
