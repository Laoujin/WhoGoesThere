<script setup lang="ts">
const base = import.meta.env.BASE_URL
</script>

<template>
  <div class="slidev-layout slide t-photo" :class="{ 'cap-top': $frontmatter.cap === 'top' }">
    <img class="photo-bg" :src="base + $frontmatter.image" alt="">
    <div class="photo-cap"><slot /></div>
  </div>
</template>
