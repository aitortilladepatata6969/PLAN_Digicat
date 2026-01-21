#version 330
in vec3 in_pos;
in vec3 in_norm;
uniform mat4 mvp;
uniform mat4 model;
out vec3 v_norm;
void main(){
    v_norm = mat3(model) * in_norm;
    gl_Position = mvp * vec4(in_pos, 1.0);
}
