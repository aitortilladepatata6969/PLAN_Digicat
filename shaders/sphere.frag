#version 330
in vec3 v_norm;
uniform vec3 base_color;
uniform vec3 light_dir;
out vec4 f_color;
void main(){
    vec3 N = normalize(v_norm);
    vec3 L = normalize(light_dir);
    float diff = max(dot(N, L), 0.0);
    float ambient = 0.25;
    vec3 color = base_color * (ambient + 0.75 * diff);
    f_color = vec4(color, 1.0);
}
