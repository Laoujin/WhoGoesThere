<script setup lang="ts">
const base = import.meta.env.BASE_URL
</script>

<template>
  <div class="slidev-layout slide t-zoom" :class="{ zoomed: $clicks >= 1, revealed: $clicks >= 2 }">
    <img class="zoom-photo" :src="base + $frontmatter.image" :style="{ transformOrigin: $frontmatter.focus }" alt="">
    <div class="zoom-tint" />
    <div class="zoom-shade" />
    <div class="zoom-cap"><slot /></div>
  </div>
</template>
