import {Config} from '@remotion/cli/config';

Config.setOverwriteOutput(true);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(96);
// Font loading + full-bleed photography: generous headroom for first frames.
Config.setDelayRenderTimeoutInMilliseconds(120000);
Config.setConcurrency(2);
